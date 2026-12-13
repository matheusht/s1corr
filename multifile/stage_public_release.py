#!/usr/bin/env python3
"""Stage the canonical v7 public-release surface into a temporary git index."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import audit_public_release as audit

REPO = audit.REPO


def release_files(include_optional_certificate=True):
    files = set(audit.REQUIRED_FINAL_EXACT)
    files.add(".gitmodules")
    files.update(audit.REPO_GITLINKS)
    if include_optional_certificate and (REPO / audit.OUT_AUDIT_CERT).exists():
        files.add(audit.OUT_AUDIT_CERT)
    for tree in audit.ENUMERATED_TREES:
        base = REPO / tree
        if base.is_dir():
            files.update(p.relative_to(REPO).as_posix() for p in base.rglob("*") if p.is_file())
    q2half = REPO / audit.Q2HALF_INPUT
    if q2half.exists():
        with q2half.open(encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                uid = json.loads(line)["id"]
                files.add(f"multifile/out/agentic_traces_v7/qwen4_ag__{uid}.jsonl")
                files.add(f"multifile/out/agentic_traces_v7/devstral_ag__{uid}.jsonl")
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True, help="temporary git index path; it is replaced if present")
    parser.add_argument("--no-optional-certificate", action="store_true", help="omit the optional release audit certificate even when present")
    args = parser.parse_args()

    index = Path(args.index).expanduser().resolve()
    files = release_files(include_optional_certificate=not args.no_optional_certificate)
    missing = [p for p in files if p not in audit.REPO_GITLINKS and not (REPO / p).exists()]
    if missing:
        print(json.dumps({"status": "missing", "missing_count": len(missing), "missing": missing[:50]}, sort_keys=True), file=sys.stderr)
        return 2

    index.parent.mkdir(parents=True, exist_ok=True)
    try:
        index.unlink()
    except FileNotFoundError:
        pass
    env = dict(os.environ)
    env["GIT_INDEX_FILE"] = str(index)
    for start in range(0, len(files), 100):
        subprocess.run(["git", "add", "--"] + files[start:start + 100], cwd=REPO, env=env, check=True)
    print(json.dumps({"status": "staged", "staged_file_count": len(files), "index": str(index)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
