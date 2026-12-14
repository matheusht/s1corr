#!/usr/bin/env python3
"""Render one exact hosted benchmark evaluation prompt from packaged inputs."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / 'PROMPT_TEMPLATE.txt').read_text()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True, help='blind input JSONL path')
    parser.add_argument('--task-id', required=True)
    parser.add_argument('--repetition', required=True, type=int, choices=[1, 2, 3])
    parser.add_argument('--token-prefix', required=True, choices=['pilot-v2', 'core200-v1', 'named-preview-v1'])
    parser.add_argument('--output', help='optional output file; prints to stdout when omitted')
    args = parser.parse_args()

    rows = [json.loads(line) for line in Path(args.input).open()]
    matches = [row for row in rows if row['task_id'] == args.task_id]
    if len(matches) != 1:
        raise SystemExit(f'expected exactly one row for {args.task_id}, found {len(matches)}')
    row = matches[0]
    prompt = TEMPLATE.format(spec=row['spec'], diff=row['diff'], task_id=row['task_id'])
    prompt += f"\nEvaluation instance token: {args.token_prefix}-repetition-{args.repetition}. This token is bookkeeping metadata, not task evidence.\n"
    digest = hashlib.sha256(prompt.encode()).hexdigest()
    if args.output:
        Path(args.output).write_text(prompt)
    else:
        print(prompt, end='')
    print(f'prompt_sha256={digest}', file=sys.stderr)


if __name__ == '__main__':
    main()
