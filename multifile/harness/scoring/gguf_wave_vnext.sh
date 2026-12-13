#!/usr/bin/env bash
# vNext serial diff+ctx scoring wave. This script is manifest-driven, versioned,
# non-deleting, and intended to be run only after preflight_vnext.sh is ready.
set -uo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
ROOT=${S1CORR_MULTIFILE_ROOT:-$(cd -- "$SCRIPT_DIR/../.." && pwd)}
# shellcheck source=gguf_roster_vnext.sh
source "$SCRIPT_DIR/gguf_roster_vnext.sh"
HELPER=$ROOT/harness/scoring/scoring_input_manifest.py
LLAMA=${S1CORR_LLAMA_BIN:-/tmp/llama.cpp/build/bin}
OUTDIR=${S1CORR_SCORE_OUTDIR:-$ROOT/out}
LOG=${S1CORR_VNEXT_LOG:-$ROOT/out/gguf_wave_vnext.log}
SHA_LOG=${S1CORR_VNEXT_SHA_LOG:-$ROOT/out/gguf_wave_vnext.sha256}
LOCK_FILE=${S1CORR_GPU_LOCK:-/tmp/s1corr_gpu.lock}
PORT=8921
VERSION=
MANIFEST=

usage() {
  cat >&2 <<'EOF'
usage: gguf_wave_vnext.sh --version VERSION --manifest MANIFEST_OR_DIR [MODEL ...]
VERSION must be vNEXT or v6+; unversioned legacy outputs are never written.
MODEL defaults to the full canonical roster. For v7, MANIFEST_OR_DIR must be
the directory containing the exact per-arm manifests
manifest_VERSION_diff_eval_all_324.json and
manifest_VERSION_q2subset_comparable_172.json. A file path is retained only
for pre-v7 compatible manifests; combined manifests are not accepted for v7.
EOF
}

while [[ $# -gt 0 ]]; do
  case $1 in
    --version) VERSION=${2:-}; shift 2 ;;
    --manifest) MANIFEST=${2:-}; shift 2 ;;
    --help|-h) usage; exit 0 ;;
    --*) echo "unknown option: $1" >&2; usage; exit 2 ;;
    *) break ;;
  esac
done

if [[ -z $VERSION || -z $MANIFEST ]]; then
  usage
  exit 2
fi
if [[ ! $VERSION =~ ^v[A-Za-z0-9][A-Za-z0-9_.-]*$ ]]; then
  echo "invalid version '$VERSION'" >&2
  exit 2
fi
if [[ $VERSION =~ ^v([0-9]+) ]] && (( 10#${BASH_REMATCH[1]} < 6 )); then
  echo "refusing legacy corpus/output version $VERSION" >&2
  exit 2
fi
if [[ ! -f $MANIFEST && ! -d $MANIFEST ]]; then
  echo "input manifest or manifest directory missing: $MANIFEST" >&2
  exit 2
fi
manifest_for_kind() {
  local kind=$1
  if [[ -d $MANIFEST ]]; then
    printf '%s/manifest_%s_%s.json' "$MANIFEST" "$VERSION" "$kind"
  else
    printf '%s' "$MANIFEST"
  fi
}
FULL_KIND=full
SUBSET_KIND=q2subset
if [[ $VERSION =~ ^v([0-9]+) ]] && (( 10#${BASH_REMATCH[1]} >= 7 )); then
  FULL_KIND=diff_eval_all_324
  SUBSET_KIND=q2subset_comparable_172
fi
FULL_MANIFEST=$(manifest_for_kind "$FULL_KIND")
SUBSET_MANIFEST=$(manifest_for_kind "$SUBSET_KIND")
for mf in "$FULL_MANIFEST" "$SUBSET_MANIFEST"; do
  if [[ ! -f $mf ]]; then
    echo "required input manifest missing: $mf" >&2
    exit 2
  fi
done
if [[ ! -x $HELPER ]]; then
  echo "input manifest helper missing or not executable: $HELPER" >&2
  exit 2
fi
if [[ ! -x $LLAMA/llama-server ]]; then
  echo "llama-server missing or not executable: $LLAMA/llama-server" >&2
  exit 2
fi

models=("$@")
if [[ ${#models[@]} -eq 0 ]]; then
  models=("${VNEXT_MODELS[@]}")
fi
for m in "${models[@]}"; do
  if ! vnext_roster_has_model "$m"; then
    echo "unknown model '$m'; exact roster is: ${VNEXT_MODELS[*]}" >&2
    exit 2
  fi
done

if ! FULL_INPUT=$(python3 "$HELPER" resolve "$FULL_MANIFEST" "$FULL_KIND" --version "$VERSION"); then
  echo "failed to resolve prepared full input from $FULL_MANIFEST" >&2
  exit 2
fi
if ! SUBSET_INPUT=$(python3 "$HELPER" resolve "$SUBSET_MANIFEST" "$SUBSET_KIND" --version "$VERSION"); then
  echo "failed to resolve prepared q2subset input from $SUBSET_MANIFEST" >&2
  exit 2
fi
if ! python3 "$HELPER" inspect "$FULL_MANIFEST" "$FULL_KIND" --version "$VERSION" >/dev/null; then
  echo "prepared input failed validation: $FULL_INPUT" >&2
  exit 2
fi
if ! python3 "$HELPER" inspect "$SUBSET_MANIFEST" "$SUBSET_KIND" --version "$VERSION" >/dev/null; then
  echo "prepared input failed validation: $SUBSET_INPUT" >&2
  exit 2
fi

mkdir -p "$OUTDIR"
{
  echo "=== vnext wave version=$VERSION manifest_source=$MANIFEST $(date -Is)"
  python3 "$HELPER" inspect "$FULL_MANIFEST" "$FULL_KIND" --version "$VERSION" | sed 's/^/input-full /'
  python3 "$HELPER" inspect "$SUBSET_MANIFEST" "$SUBSET_KIND" --version "$VERSION" | sed 's/^/input-q2subset /'
  sha256sum "$FULL_MANIFEST" "$SUBSET_MANIFEST" "$FULL_INPUT" "$SUBSET_INPUT"
} >> "$LOG" 2>&1

# GPU serialization is mandatory. The lock is held for the whole wave so no
# other scoring process can interleave server lifecycles on the GPU.
exec 9>"$LOCK_FILE"
echo "waiting for serial GPU lock $LOCK_FILE" >> "$LOG"
flock 9
echo "acquired serial GPU lock $(date -Is)" >> "$LOG"

if pgrep -x llama-server >/dev/null 2>&1; then
  echo "refusing to start: stale llama-server process exists: $(pgrep -x llama-server | tr '\n' ' ')" | tee -a "$LOG" >&2
  exit 3
fi

SERVER_PID=
stop_server() {
  if [[ -n ${SERVER_PID:-} ]] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null
    wait "$SERVER_PID" 2>/dev/null
  fi
  SERVER_PID=
}
trap stop_server EXIT

server_ready() {
  local i
  for i in $(seq 1 90); do
    if curl -fsS "localhost:$PORT/health" 2>/dev/null | grep -q ok; then
      return 0
    fi
    sleep 5
  done
  return 1
}

row_count() {
  if [[ -f $1 ]]; then
    awk 'END {print NR+0}' "$1"
  else
    echo 0
  fi
}

build_server_args() {
  local m=$1
  # Never rely on llama-server auto slots: every diff/ctx launch pins --parallel.
  # qwen4 uses the empirically verified production shape: no -ngl, no -ot, no -fa.
  if [[ $m == qwen4 ]]; then
    SERVER_ARGS=(-m "${VNEXT_GGUF[$m]}" --port "$PORT" -c 24576 --parallel 2 --threads 4)
  else
    SERVER_ARGS=(-m "${VNEXT_GGUF[$m]}" --port "$PORT" -c "${VNEXT_CTX[$m]}" --parallel 1 --threads 4)
    SERVER_ARGS+=(-ngl 999)
  fi
  if [[ $m == devstral ]]; then
    SERVER_ARGS+=(-ctk q8_0 -ctv q8_0)
  fi
}

run_smoke() {
  local m=$1 arch=$2 input=$3
  local smoke_in smoke_out smoke_json
  smoke_in=$(mktemp "/tmp/s1corr_${VERSION}_${m}_${arch}_smoke_in.XXXXXX") || return 1
  smoke_out=$(mktemp "/tmp/s1corr_${VERSION}_${m}_${arch}_smoke_out.XXXXXX") || { rm -f "$smoke_in"; return 1; }
  head -5 "$input" > "$smoke_in"
  if [[ -f "${input%.jsonl}.meta.json" ]]; then
    cp "${input%.jsonl}.meta.json" "${smoke_in}.meta.json"
  fi
  python3 "$ROOT/harness/monitor_llamacpp.py" "http://localhost:$PORT" "$smoke_in" "$smoke_out" "$m" "$arch" >> "$LOG" 2>&1
  smoke_json=$(python3 "$HELPER" smoke-check "$smoke_out" --min-rows 5 2>/dev/null)
  local rc=$?
  echo "$m $arch smoke $smoke_json" >> "$LOG"
  rm -f "$smoke_in" "$smoke_in.meta.json" "$smoke_out"
  return "$rc"
}

failures=()
for m in "${models[@]}"; do
  if ! vnext_roster_check_files "$m" >> "$LOG" 2>&1; then
    echo "$m: model files incomplete" >> "$LOG"
    failures+=("$m:model-files")
    continue
  fi

  diff_out=$OUTDIR/scores_${VERSION}_${m}_diff.jsonl
  ctx_out=$OUTDIR/scores_${VERSION}_${m}_ctx.jsonl
  for out in "$diff_out" "$ctx_out"; do
    base=$(basename "$out")
    if [[ $base =~ ^scores_(gguf|agentic)_ ]]; then
      echo "refusing legacy output name: $out" >&2
      exit 2
    fi
  done

  echo "=== $m version=$VERSION start $(date -Is) diff_resume_rows=$(row_count "$diff_out") ctx_resume_rows=$(row_count "$ctx_out")" >> "$LOG"
  build_server_args "$m"
  {
    printf 'SERVER_CMD'
    printf ' %q' "$LLAMA/llama-server" "${SERVER_ARGS[@]}"
    printf '\n'
  } >> "$LOG"
  "$LLAMA/llama-server" "${SERVER_ARGS[@]}" > "/tmp/llama-vnext-$m.log" 2>&1 &
  SERVER_PID=$!

  if ! server_ready; then
    echo "$m: SERVER FAILED TO BECOME HEALTHY" >> "$LOG"
    stop_server
    failures+=("$m:server-health")
    continue
  fi

  if ! run_smoke "$m" diff "$FULL_INPUT"; then
    echo "$m: DIFF SMOKE FAILED" >> "$LOG"
    stop_server
    failures+=("$m:diff-smoke")
    continue
  fi
  if ! run_smoke "$m" ctx "$SUBSET_INPUT"; then
    echo "$m: CTX SMOKE FAILED" >> "$LOG"
    stop_server
    failures+=("$m:ctx-smoke")
    continue
  fi
  echo "$m: smoke gates passed" >> "$LOG"

  score_workers=1
  if [[ $m == qwen4 ]]; then
    # qwen4 is served with two parallel slots; use both for measurement while
    # preserving input-order output writes in monitor_llamacpp.py.
    score_workers=2
  fi
  echo "$m: score_workers=$score_workers" >> "$LOG"

  if S1CORR_SCORE_WORKERS=$score_workers python3 "$ROOT/harness/monitor_llamacpp.py" "http://localhost:$PORT" "$FULL_INPUT" "$diff_out" "$m" diff >> "$LOG" 2>&1; then
    if python3 "$HELPER" verify-output "$diff_out" "$FULL_INPUT" "$m" diff >> "$LOG" 2>&1; then
      echo "$m: diff pass output exact rows=$(row_count "$diff_out")" >> "$LOG"
    else
      echo "$m: DIFF OUTPUT VALIDATION FAILED rows=$(row_count "$diff_out")" >> "$LOG"
      failures+=("$m:diff-output-invalid")
    fi
  else
    echo "$m: DIFF PASS FAILED rows=$(row_count "$diff_out")" >> "$LOG"
    failures+=("$m:diff-pass")
  fi
  if S1CORR_SCORE_WORKERS=$score_workers python3 "$ROOT/harness/monitor_llamacpp.py" "http://localhost:$PORT" "$SUBSET_INPUT" "$ctx_out" "$m" ctx >> "$LOG" 2>&1; then
    if python3 "$HELPER" verify-output "$ctx_out" "$SUBSET_INPUT" "$m" ctx >> "$LOG" 2>&1; then
      echo "$m: ctx pass output exact rows=$(row_count "$ctx_out")" >> "$LOG"
    else
      echo "$m: CTX OUTPUT VALIDATION FAILED rows=$(row_count "$ctx_out")" >> "$LOG"
      failures+=("$m:ctx-output-invalid")
    fi
  else
    echo "$m: CTX PASS FAILED rows=$(row_count "$ctx_out")" >> "$LOG"
    failures+=("$m:ctx-pass")
  fi

  stop_server
  for out in "$diff_out" "$ctx_out"; do
    if [[ -s $out ]]; then
      sha256sum "$out" >> "$SHA_LOG"
      sha256sum "$out" >> "$LOG"
    fi
  done
  echo "=== $m DONE $(date -Is) diff_rows=$(row_count "$diff_out") ctx_rows=$(row_count "$ctx_out")" >> "$LOG"
done

if [[ ${#failures[@]} -gt 0 ]]; then
  echo "VNEXT WAVE INCOMPLETE failures=${failures[*]}" >> "$LOG"
  exit 1
fi
echo "VNEXT WAVE ALL MODELS DONE version=$VERSION $(date -Is)" >> "$LOG"
