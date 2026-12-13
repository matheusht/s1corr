#!/usr/bin/env bash
# vNext serial agentic scoring runner. Manifest-driven, versioned, non-deleting,
# and fixed to the required --parallel 2 -c 24576 serving shape.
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
PORT=8922
VERSION=
MANIFEST=

usage() {
  cat >&2 <<'EOF'
usage: gguf_wave_agentic_vnext.sh --version VERSION --manifest MANIFEST_OR_DIR MODEL
Exactly one model is scored per invocation. VERSION must be vNEXT or v6+.
For v7, MANIFEST_OR_DIR must be the directory containing the exact per-arm
manifest_VERSION_q2half_comparable_86.json, or that exact per-arm manifest
file itself. Combined manifests are not accepted for v7. Legacy unversioned
outputs are never written.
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

if [[ -z $VERSION || -z $MANIFEST || $# -ne 1 ]]; then
  usage
  exit 2
fi
m=$1
if [[ ! $VERSION =~ ^v[A-Za-z0-9][A-Za-z0-9_.-]*$ ]]; then
  echo "invalid version '$VERSION'" >&2
  exit 2
fi
if [[ $VERSION =~ ^v([0-9]+) ]] && (( 10#${BASH_REMATCH[1]} < 6 )); then
  echo "refusing legacy corpus/output version $VERSION" >&2
  exit 2
fi
if ! vnext_roster_has_model "$m"; then
  echo "unknown model '$m'; exact roster is: ${VNEXT_MODELS[*]}" >&2
  exit 2
fi
if [[ ! -f $MANIFEST && ! -d $MANIFEST ]]; then
  echo "input manifest or manifest directory missing: $MANIFEST" >&2
  exit 2
fi
AGENTIC_KIND=q2half
if [[ $VERSION =~ ^v([0-9]+) ]] && (( 10#${BASH_REMATCH[1]} >= 7 )); then
  AGENTIC_KIND=q2half_comparable_86
fi
if [[ -d $MANIFEST ]]; then
  AGENTIC_MANIFEST=$MANIFEST/manifest_${VERSION}_${AGENTIC_KIND}.json
else
  AGENTIC_MANIFEST=$MANIFEST
fi
if [[ ! -f $AGENTIC_MANIFEST ]]; then
  echo "required input manifest missing: $AGENTIC_MANIFEST" >&2
  exit 2
fi
if [[ ! -x $HELPER ]]; then
  echo "input manifest helper missing or not executable: $HELPER" >&2
  exit 2
fi
if [[ ! -x $LLAMA/llama-server ]]; then
  echo "llama-server missing or not executable: $LLAMA/llama-server" >&2
  exit 2
fi

if ! AGENTIC_INPUT=$(python3 "$HELPER" resolve "$AGENTIC_MANIFEST" "$AGENTIC_KIND" --version "$VERSION"); then
  echo "failed to resolve prepared q2half input from $AGENTIC_MANIFEST" >&2
  exit 2
fi
if ! python3 "$HELPER" inspect "$AGENTIC_MANIFEST" "$AGENTIC_KIND" --version "$VERSION" >/dev/null; then
  echo "prepared input failed validation: $AGENTIC_INPUT" >&2
  exit 2
fi
if ! vnext_roster_check_files "$m"; then
  echo "model files incomplete for $m" >&2
  exit 2
fi

out=$OUTDIR/scores_${VERSION}_${m}_agentic.jsonl
base=$(basename "$out")
if [[ $base =~ ^scores_(gguf|agentic)_ ]]; then
  echo "refusing legacy output name: $out" >&2
  exit 2
fi

mkdir -p "$OUTDIR"
{
  echo "=== vnext agentic version=$VERSION model=$m manifest_source=$MANIFEST $(date -Is)"
  python3 "$HELPER" inspect "$AGENTIC_MANIFEST" "$AGENTIC_KIND" --version "$VERSION" | sed 's/^/input-q2half /'
  sha256sum "$AGENTIC_MANIFEST" "$AGENTIC_INPUT"
} >> "$LOG" 2>&1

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

# qwen4 was health+chat verified in this exact production shape without -ot/-fa;
# flash attention was slightly slower on the measured T4 prompt workload, so it stays off.
SERVER_ARGS=(-m "${VNEXT_GGUF[$m]}" --port "$PORT" --parallel 2 -c 24576 --threads 4)
if [[ $m != qwen4 ]]; then
  SERVER_ARGS+=(-ngl 999)
fi
if [[ $m == devstral ]]; then
  SERVER_ARGS+=(-ctk q8_0 -ctv q8_0)
fi

echo "=== $m agentic version=$VERSION start $(date -Is) resume_rows=$(row_count "$out")" >> "$LOG"
{
  printf 'SERVER_CMD'
  printf ' %q' "$LLAMA/llama-server" "${SERVER_ARGS[@]}"
  printf '\n'
} >> "$LOG"
"$LLAMA/llama-server" "${SERVER_ARGS[@]}" > "/tmp/llama-ag-vnext-$m.log" 2>&1 &
SERVER_PID=$!

if ! server_ready; then
  echo "$m agentic: SERVER FAILED TO BECOME HEALTHY" >> "$LOG"
  exit 1
fi

smoke_in=$(mktemp "/tmp/s1corr_${VERSION}_${m}_agentic_smoke_in.XXXXXX")
smoke_out=$(mktemp "/tmp/s1corr_${VERSION}_${m}_agentic_smoke_out.XXXXXX")
smoke_trace=$(mktemp -d "/tmp/s1corr_${VERSION}_${m}_agentic_smoke_traces.XXXXXX")
head -5 "$AGENTIC_INPUT" > "$smoke_in"
if [[ -f "${AGENTIC_INPUT%.jsonl}.meta.json" ]]; then
  cp "${AGENTIC_INPUT%.jsonl}.meta.json" "${smoke_in}.meta.json"
fi
python3 "$ROOT/harness/monitor_agentic_llamacpp.py" "http://localhost:$PORT" "$smoke_in" "$smoke_out" "${m}_ag_smoke" "$smoke_trace" >> "$LOG" 2>&1
smoke_json=$(python3 "$HELPER" smoke-check "$smoke_out" --min-rows 5 2>/dev/null)
smoke_rc=$?
echo "$m agentic smoke $smoke_json" >> "$LOG"
rm -f "$smoke_in" "$smoke_in.meta.json" "$smoke_out"
rm -rf -- "$smoke_trace"
if [[ $smoke_rc -ne 0 ]]; then
  echo "$m agentic: SMOKE FAILED" >> "$LOG"
  exit 1
fi
echo "$m agentic: smoke gate passed" >> "$LOG"

TRACE_DIR=$OUTDIR/agentic_traces_${VERSION}
echo "$m agentic: trace_dir=$TRACE_DIR" >> "$LOG"
if python3 "$ROOT/harness/monitor_agentic_llamacpp.py" "http://localhost:$PORT" "$AGENTIC_INPUT" "$out" "${m}_ag" "$TRACE_DIR" >> "$LOG" 2>&1; then
  if python3 "$HELPER" verify-output "$out" "$AGENTIC_INPUT" "$m" agentic >> "$LOG" 2>&1; then
    echo "$m agentic: scoring output exact rows=$(row_count "$out")" >> "$LOG"
    rc=0
  else
    echo "$m agentic: OUTPUT VALIDATION FAILED rows=$(row_count "$out")" >> "$LOG"
    rc=1
  fi
else
  echo "$m agentic: SCORING FAILED rows=$(row_count "$out")" >> "$LOG"
  rc=1
fi
stop_server
if [[ -s $out ]]; then
  sha256sum "$out" >> "$SHA_LOG"
  sha256sum "$out" >> "$LOG"
fi
echo "=== $m agentic DONE $(date -Is) rows=$(row_count "$out") rc=$rc" >> "$LOG"
exit "$rc"
