#!/usr/bin/env python3
"""Build network-independent git bundles for the pinned upstream repo snapshots."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTER = ROOT.parent
REPOS = ROOT / "repos"
VENDOR = ROOT / "vendor" / "upstream_bundles"
PINS = ROOT / "out" / "upstream_repo_pins_v7.json"


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout.strip()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_pins():
    data = json.load(open(PINS, encoding="utf-8"))
    rows = data.get("repos") or data.get("rows") or data
    if isinstance(rows, dict):
        rows = [dict(v, repo=k) for k, v in sorted(rows.items())]
    if not isinstance(rows, list):
        raise ValueError("unrecognized upstream pin schema")
    return rows


def pin_row_repo(row):
    return row.get("repo") or row.get("name") or Path(str(row.get("path", ""))).name


def main():
    rows = load_pins()
    VENDOR.mkdir(parents=True, exist_ok=True)
    entries = []
    errors = []
    for row in rows:
        repo = pin_row_repo(row)
        expected = row.get("outer_gitlink_expected_sha") or row.get("restoration_sha") or row.get("local_head_sha")
        url = row.get("canonical_upstream_url") or row.get("url")
        rdir = REPOS / repo
        bundle = VENDOR / f"{repo}.bundle"
        try:
            if not repo or not expected or not rdir.is_dir():
                raise ValueError("missing repo directory or outer pin")
            head = run(["git", "rev-parse", "HEAD"], cwd=rdir)
            if head != expected:
                raise ValueError(f"HEAD {head} != outer pin {expected}")
            run(["git", "cat-file", "-e", f"{expected}^{{commit}}"], cwd=rdir)
            tmp = bundle.with_suffix(".bundle.tmp")
            if tmp.exists():
                tmp.unlink()
            run(["git", "bundle", "create", str(tmp), "HEAD"], cwd=rdir)
            os.replace(tmp, bundle)
            heads = run(["git", "bundle", "list-heads", str(bundle)])
            if expected not in heads:
                raise ValueError("bundle heads do not contain the outer pin")
            entries.append({
                "repo": repo,
                "canonical_upstream_url": url,
                "restoration_sha": expected,
                "bundle": str(bundle.relative_to(ROOT)),
                "bundle_sha256": sha_file(bundle),
                "bundle_bytes": bundle.stat().st_size,
                "source": "HEAD at outer gitlink pin; ancestors include the corpus base commits",
            })
        except Exception as exc:
            errors.append({"repo": repo, "error": str(exc)[:500]})
    manifest = {
        "schema_version": "s1corr-upstream-bundles-v1",
        "repos": entries,
        "errors": errors,
        "restore_command": "python3 multifile/restore_upstream_bundles.py",
        "offline_semantics": "after restore_upstream_bundles.py completes, corpus materialization and verify_v7.sh require no upstream network access",
    }
    mf = VENDOR / "manifest.json"
    with open(mf, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"repos": len(entries), "errors": errors, "bytes": sum(x["bundle_bytes"] for x in entries), "manifest": str(mf)}, sort_keys=True))
    return 1 if errors or len(entries) != len(rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
