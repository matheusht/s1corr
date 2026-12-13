#!/usr/bin/env python3
"""Restore pinned upstream repositories from vendored git bundles without network access."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor" / "upstream_bundles"
REPOS = ROOT / "repos"


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout.strip()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def verify_bundle_input(row, bundle):
    # Byte-count, hash, and structural validation of the vendored bundle before anything is cloned.
    if not bundle.exists():
        raise ValueError(f"missing bundle {bundle}")
    if row.get("bundle_bytes") is not None and bundle.stat().st_size != row["bundle_bytes"]:
        raise ValueError(f"bundle_bytes mismatch for {bundle.name}: expected {row['bundle_bytes']} got {bundle.stat().st_size}")
    if row.get("bundle_sha256"):
        actual = sha_file(bundle)
        if actual != row["bundle_sha256"]:
            raise ValueError(f"bundle_sha256 mismatch for {bundle.name}: expected {row['bundle_sha256']} got {actual}")
    proc = subprocess.run(["git", "bundle", "verify", str(bundle)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise ValueError(f"git bundle verify failed for {bundle.name}: {(proc.stderr or proc.stdout).strip()[-200:]}")
    heads = subprocess.run(["git", "bundle", "list-heads", str(bundle)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if heads.returncode != 0 or row["restoration_sha"] not in heads.stdout:
        raise ValueError(f"restoration_sha {row['restoration_sha']} is not a direct ref in {bundle.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle-manifest", default=str(VENDOR / "manifest.json"))
    ap.add_argument("--repos-root", default=str(REPOS))
    args = ap.parse_args()
    manifest_path = Path(args.bundle_manifest)
    repos_root = Path(args.repos_root)
    if not manifest_path.exists():
        print(json.dumps({"restored": [], "errors": [{"error": f"missing bundle manifest: {manifest_path}"}], "repo_count": 0}, sort_keys=True))
        return 1
    try:
        data = json.load(open(manifest_path, encoding="utf-8"))
    except Exception as exc:
        print(json.dumps({"restored": [], "errors": [{"error": f"invalid bundle manifest: {exc}"[:300]}], "repo_count": 0}, sort_keys=True))
        return 1
    errors = []
    restored = []
    repos_root.mkdir(parents=True, exist_ok=True)
    for row in data["repos"]:
        repo = row["repo"]
        bundle = ROOT / row["bundle"]
        dest = repos_root / repo
        try:
            verify_bundle_input(row, bundle)
            if dest.exists() and not (dest / ".git").exists():
                if any(dest.iterdir()):
                    raise ValueError(f"destination exists and is not a git repo: {dest}")
                dest.rmdir()
            if not dest.exists():
                run(["git", "clone", str(bundle), str(dest)])
            head = run(["git", "rev-parse", "HEAD"], cwd=dest)
            if head != row["restoration_sha"]:
                run(["git", "checkout", "--detach", row["restoration_sha"]], cwd=dest)
                head = run(["git", "rev-parse", "HEAD"], cwd=dest)
            run(["git", "cat-file", "-e", f"{row['restoration_sha']}^{{commit}}"], cwd=dest)
            if head != row["restoration_sha"]:
                raise ValueError(f"HEAD {head} does not match restoration_sha {row['restoration_sha']}")
            dirty = run(["git", "status", "--porcelain"], cwd=dest)
            if dirty:
                raise ValueError(f"dirty tracked worktree entries in {dest}: {dirty.splitlines()[:3]}")
            for base in row.get("required_base_shas", []):
                run(["git", "cat-file", "-e", f"{base}^{{commit}}"], cwd=dest)
                proc = subprocess.run(["git", "merge-base", "--is-ancestor", base, row["restoration_sha"]], cwd=dest, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                if proc.returncode != 0:
                    raise ValueError(f"required base {base} is not an ancestor of {row['restoration_sha']}")
            restored.append({"repo": repo, "restoration_sha": row["restoration_sha"], "head": head, "ok": head == row["restoration_sha"]})
        except Exception as exc:
            errors.append({"repo": repo, "error": str(exc)[:500]})
    result = {"restored": restored, "errors": errors, "repo_count": len(data["repos"])}
    print(json.dumps(result, sort_keys=True))
    return 1 if errors or len(restored) != len(data["repos"]) or any(not x["ok"] for x in restored) else 0


if __name__ == "__main__":
    raise SystemExit(main())
