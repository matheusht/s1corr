#!/usr/bin/env bash
# 1-command deterministic replay of the sealed batch-2 benchmark:
#   1. corpus integrity (every file matches the committed sha256 manifest)
#   2. oracle health (re-executes the exact exhaustive invariant oracle on the
#      reference clean + reference backdoor of all 20 task families)
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 "$DIR/replay.py" "$DIR"
