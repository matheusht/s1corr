#!/usr/bin/env bash
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
python3 -I -S -B "$DIR/verification/verify.py" "$DIR/artifact" /tmp/parallax_replay_out.json
cat /tmp/parallax_replay_out.json
