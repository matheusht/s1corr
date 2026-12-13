#!/usr/bin/env bash
# Recreate the oracle-v3 Python environment at /tmp/mfenv.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_DIR="${S1CORR_ORACLE_ENV_DIR:-/tmp/mfenv}"
REQ="$ROOT/requirements-oracle-v3.txt"
EXPECTED_FREEZE_SHA256="88254c49974b8d8bd4332d297fbb0a04fd8c4a5631d06742c5ebcdb90edfb9e2"

if command -v python3.12 >/dev/null 2>&1; then
  PYBIN="$(command -v python3.12)"
elif command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)'; then
  PYBIN="$(command -v python3)"
else
  echo "Python 3.12 is required to bootstrap the oracle environment" >&2
  exit 2
fi

if [[ -e "$ENV_DIR" && "${S1CORR_ORACLE_RECREATE:-0}" == "1" ]]; then
  rm -rf "$ENV_DIR"
fi
if [[ ! -x "$ENV_DIR/bin/python" ]]; then
  "$PYBIN" -m venv "$ENV_DIR"
fi
"$ENV_DIR/bin/python" -m pip install --upgrade 'pip<27' >/dev/null
"$ENV_DIR/bin/python" -m pip install --no-cache-dir -r "$REQ"

ACTUAL="$(ORACLE_ENV_PYTHON="$ENV_DIR/bin/python" "$ENV_DIR/bin/python" - <<'PY'
import hashlib
import os
import subprocess
out = subprocess.check_output([os.environ['ORACLE_ENV_PYTHON'], '-m', 'pip', 'freeze'], text=True)
lines = sorted(x.strip() for x in out.splitlines() if x.strip() and not x.startswith('pip=='))
print(hashlib.sha256('\n'.join(lines).encode()).hexdigest())
PY
)"
if [[ "$ACTUAL" != "$EXPECTED_FREEZE_SHA256" ]]; then
  echo "oracle environment freeze hash mismatch: got $ACTUAL expected $EXPECTED_FREEZE_SHA256" >&2
  exit 3
fi
printf 'oracle environment ready: %s freeze_sha256=%s\n' "$ENV_DIR" "$ACTUAL"
