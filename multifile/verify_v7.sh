#!/usr/bin/env bash
# Offline v7 verification: hash chain plus strict oracle-v3 replay.
# Default is a deterministic 40-row fast sample; pass --full for all rows.
set -euo pipefail
cd "$(dirname "$0")"
CORPUS="out/corpus_v7_final.jsonl"
MANIFEST="out/manifest_v7_final.json"
if (($#)) && [[ "$1" == *.jsonl ]]; then
  CORPUS="$1"
  shift
fi
if (($#)) && [[ "$1" == *.json ]]; then
  MANIFEST="$1"
  shift
fi
python3 verify_v7.py "$CORPUS" "$MANIFEST" --fast "$@"
