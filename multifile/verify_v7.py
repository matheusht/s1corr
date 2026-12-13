#!/usr/bin/env python3
"""Offline v7 corpus hash + strict oracle-v3 replay verifier."""
import argparse
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "harness"))
import oracle_v3


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def display_path(path):
    path = Path(path).resolve()
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl_lines(path):
    rows = []
    with open(path, "rb") as f:
        for line in f:
            if line.strip():
                rows.append((line.rstrip(b"\n"), json.loads(line)))
    return rows


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout


def oracle_one(payload):
    item, suite = payload
    try:
        result = oracle_v3.verify_item(item, witness_suite=suite)
    except Exception as exc:
        result = {"id": item.get("id"), "verdict": "HARNESS_ERROR", "valid": False, "strict_admission": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
    return {
        "id": item.get("id"),
        "kind": item.get("kind"),
        "verdict": result.get("verdict"),
        "valid": bool(result.get("valid")),
        "strict_admission": bool(result.get("strict_admission")),
        "replay_match": bool((result.get("replay") or {}).get("match")),
        "evidence_sha256": result.get("evidence_sha256"),
        "result": result,
    }


def freeze_sha256(env_python):
    try:
        out = subprocess.check_output([str(env_python), "-m", "pip", "freeze"], text=True)
        lines = sorted(x.strip() for x in out.splitlines() if x.strip() and not x.startswith("pip=="))
        return hashlib.sha256("\n".join(lines).encode()).hexdigest()
    except Exception:
        return None


def check_oracle_identity(oracle_lock, manifest_oracle):
    # Pin the imported oracle against the frozen lock and manifest; self-reported identity alone is not validation.
    errors = []
    if oracle_lock is None:
        errors.append({"check": "oracle_identity_pin", "error": "missing or invalid oracle_env_lock_v3.json"})
        return errors
    for field, actual, expected in [
        ("oracle_version", oracle_v3.ORACLE_V3_VERSION, oracle_lock.get("oracle_version")),
        ("oracle_code_sha256", oracle_v3.oracle_code_sha256(), oracle_lock.get("oracle_code_sha256")),
        ("environment_lock_sha256", oracle_v3.environment_lock_sha256(), oracle_lock.get("environment_lock_sha256")),
    ]:
        if not expected:
            errors.append({"check": "oracle_identity_pin", "field": field, "error": "lock field missing"})
        elif actual != expected:
            errors.append({"check": "oracle_identity_pin", "field": field, "expected": expected, "actual": actual})
    for key, lock_key in (("version", "oracle_version"), ("code_sha256", "oracle_code_sha256"), ("environment_lock_sha256", "environment_lock_sha256")):
        if manifest_oracle.get(key) and manifest_oracle[key] != oracle_lock.get(lock_key):
            errors.append({"check": "oracle_identity_pin", "field": f"manifest.{key}", "expected": oracle_lock.get(lock_key), "actual": manifest_oracle[key]})
    if manifest_oracle.get("pip_freeze_sha256") and manifest_oracle["pip_freeze_sha256"] != oracle_lock.get("pip_freeze_sha256_sorted_no_trailing_newline"):
        errors.append({"check": "oracle_identity_pin", "field": "manifest.pip_freeze_sha256", "expected": oracle_lock.get("pip_freeze_sha256_sorted_no_trailing_newline"), "actual": manifest_oracle["pip_freeze_sha256"]})
    return errors


def check_bundle_entry(row, root=None):
    # Hash/byte-verify one vendored bundle and validate it with git bundle verify.
    root = root or ROOT
    errors = []
    bundle = root / row["bundle"]
    if not bundle.exists():
        return [{"repo": row.get("repo"), "check": "bundle_integrity", "error": f"missing bundle {row['bundle']}"}]
    if row.get("bundle_bytes") is not None and bundle.stat().st_size != row["bundle_bytes"]:
        errors.append({"repo": row.get("repo"), "check": "bundle_bytes", "expected": row["bundle_bytes"], "actual": bundle.stat().st_size})
    if row.get("bundle_sha256"):
        actual = sha_file(bundle)
        if actual != row["bundle_sha256"]:
            errors.append({"repo": row.get("repo"), "check": "bundle_sha256", "expected": row["bundle_sha256"], "actual": actual})
    if errors:
        return errors
    proc = subprocess.run(["git", "bundle", "verify", str(bundle)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        errors.append({"repo": row.get("repo"), "check": "git_bundle_verify", "error": (proc.stderr or proc.stdout).strip()[-300:]})
    heads = subprocess.run(["git", "bundle", "list-heads", str(bundle)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if heads.returncode != 0 or row["restoration_sha"] not in heads.stdout:
        errors.append({"repo": row.get("repo"), "check": "restoration_sha_in_bundle", "error": "restoration_sha is not a direct ref in the bundle"})
    return errors


def check_repo_objects(rdir, bases, restoration_sha=None):
    # Validate object existence, ancestor relationships, and exact HEAD in one restored worktree.
    errors = []
    repo = Path(rdir).name
    if restoration_sha:
        try:
            head = run(["git", "rev-parse", "HEAD"], cwd=rdir).decode().strip()
        except Exception:
            head = None
        if head != restoration_sha:
            errors.append({"repo": repo, "check": "restoration_head", "expected": restoration_sha, "actual": head})
        try:
            dirty = run(["git", "status", "--porcelain"], cwd=rdir).decode().strip()
        except Exception:
            dirty = None
        if dirty:
            errors.append({"repo": repo, "check": "worktree_dirty", "entries": dirty.splitlines()[:5]})
    for sha in bases:
        try:
            run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=rdir)
        except Exception:
            errors.append({"repo": repo, "check": "missing_base_object", "base_sha": sha})
            continue
        if restoration_sha:
            proc = subprocess.run(["git", "merge-base", "--is-ancestor", sha, restoration_sha], cwd=rdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if proc.returncode != 0:
                errors.append({"repo": repo, "check": "base_not_ancestor", "base_sha": sha, "restoration_sha": restoration_sha})
    return errors


def verify_upstream_inputs(manifest, rows, root=None):
    # Correlate release pins, bundle hashes, and restored worktrees; fail closed on any mismatch.
    root = root or ROOT
    errors = []
    upstream = manifest.get("upstream") or {}
    pins_path = root / "out/upstream_repo_pins_v7.json"
    bundle_manifest_path = root / "vendor/upstream_bundles/manifest.json"
    pins = None
    bundle_manifest = None
    for rel, recorded, path in (("pins", upstream.get("pins_sha256"), pins_path), ("bundles_manifest", upstream.get("bundles_manifest_sha256"), bundle_manifest_path)):
        if recorded:
            if not path.exists():
                errors.append({"check": "upstream_file_missing", "file": rel, "path": str(path)})
            elif sha_file(path) != recorded:
                errors.append({"check": "upstream_file_sha256", "file": rel, "expected": recorded, "actual": sha_file(path)})
    if pins_path.exists():
        try:
            pins = json.load(open(pins_path, encoding="utf-8"))
        except Exception as exc:
            errors.append({"check": "upstream_pins_invalid", "error": str(exc)[:200]})
    else:
        errors.append({"check": "upstream_file_missing", "file": "pins", "path": str(pins_path)})
    if bundle_manifest_path.exists():
        try:
            bundle_manifest = json.load(open(bundle_manifest_path, encoding="utf-8"))
        except Exception as exc:
            errors.append({"check": "bundle_manifest_invalid", "error": str(exc)[:200]})
    else:
        errors.append({"check": "upstream_file_missing", "file": "bundles_manifest", "path": str(bundle_manifest_path)})

    restoration = {}
    if bundle_manifest:
        for row in bundle_manifest.get("repos", []):
            errors.extend(check_bundle_entry(row, root=root))
            restoration[row["repo"]] = row["restoration_sha"]
    pin_repos = (pins or {}).get("repos") or {}
    if pins is not None and not pin_repos:
        errors.append({"check": "upstream_pins_invalid", "error": "no repos entries"})
    for repo, pin in sorted(pin_repos.items()):
        # local_head_sha is informational and mutable; the immutable pin is restoration_sha/outer_gitlink_expected_sha.
        pin_sha = pin.get("restoration_sha") or pin.get("outer_gitlink_expected_sha") or pin.get("local_head_sha")
        if not pin_sha:
            errors.append({"check": "pin_restoration_mismatch", "repo": repo, "error": "pin has no immutable restoration sha"})
        elif repo in restoration and pin_sha != restoration[repo]:
            errors.append({"check": "pin_restoration_mismatch", "repo": repo, "pin_sha": pin_sha, "restoration_sha": restoration[repo]})
        pinned_bases = set(pin.get("required_base_shas") or [])
        if pinned_bases:
            corpus_bases = {r.get("base_sha") for r in rows if r.get("repo") == repo and r.get("base_sha")}
            missing = sorted(corpus_bases - pinned_bases)
            if missing:
                errors.append({"check": "pin_required_bases_incomplete", "repo": repo, "missing": missing[:10]})
        for detail in pin.get("required_base_details") or []:
            if detail.get("object_exists") is not True or detail.get("ancestor_of_restoration_sha") is not True:
                errors.append({"check": "pin_base_detail_invalid", "repo": repo, "base_sha": detail.get("base_sha")})
    if bundle_manifest:
        for repo in sorted(set(restoration) - set(pin_repos)):
            if pins is not None:
                errors.append({"check": "pin_missing_repo", "repo": repo})

    for repo in sorted({r.get("repo") for r in rows if r.get("repo")}):
        bases = sorted({r.get("base_sha") for r in rows if r.get("repo") == repo and r.get("base_sha")})
        rdir = root / "repos" / repo
        if not (rdir / ".git").exists():
            errors.append({"check": "offline_upstream_objects", "repo": repo, "error": "restored worktree missing"})
            continue
        errors.extend(check_repo_objects(rdir, bases, restoration.get(repo)))
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus", nargs="?", default=str(ROOT / "out/corpus_v7_final.jsonl"))
    ap.add_argument("manifest", nargs="?", default=str(ROOT / "out/manifest_v7_final.json"))
    ap.add_argument("--fast", action="store_true", help="verify a deterministic 40-row sample")
    ap.add_argument("--full", action="store_true", help="verify every row even if --fast was inherited")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--certificate", default=str(ROOT / "out/verify_v7_certificate.json"))
    args = ap.parse_args()
    fast = args.fast and not args.full
    corpus_path = Path(args.corpus)
    manifest_path = Path(args.manifest)
    errors = []
    started = time.time()
    if not corpus_path.exists():
        raise SystemExit(f"missing corpus: {corpus_path}")
    if not manifest_path.exists():
        raise SystemExit(f"missing manifest: {manifest_path}")
    manifest = json.load(open(manifest_path, encoding="utf-8"))
    raw_rows = read_jsonl_lines(corpus_path)
    rows = [row for _line, row in raw_rows]
    corpus_sha = sha_file(corpus_path)
    if manifest.get("corpus_sha256") and manifest["corpus_sha256"] != corpus_sha:
        errors.append({"check": "corpus_sha256", "expected": manifest["corpus_sha256"], "actual": corpus_sha})
    expected_rows = manifest.get("counts", {}).get("rows") or manifest.get("rows") or len(rows)
    if expected_rows != len(rows):
        errors.append({"check": "row_count", "expected": expected_rows, "actual": len(rows)})
    item_manifest = manifest.get("items", {})
    if isinstance(item_manifest, list):
        item_manifest = {x["id"]: x for x in item_manifest}
    line_mismatches = []
    for line, row in raw_rows:
        expected = (item_manifest.get(row.get("id")) or {}).get("line_sha256") or (item_manifest.get(row.get("id")) or {}).get("sha256")
        if expected and sha_bytes(line) != expected:
            line_mismatches.append(row.get("id"))
    if line_mismatches:
        errors.append({"check": "item_line_hashes", "mismatches": line_mismatches[:20], "count": len(line_mismatches)})

    # Oracle identity pin: compare the imported oracle against the frozen lock and the manifest, not its self-report.
    lock_path = ROOT / "oracle_env_lock_v3.json"
    oracle_lock = None
    if lock_path.exists():
        try:
            oracle_lock = json.load(open(lock_path, encoding="utf-8"))
        except Exception:
            oracle_lock = None
    errors.extend(check_oracle_identity(oracle_lock, manifest.get("oracle") or {}))

    # Offline upstream preflight: pins, bundle hashes, git bundle verify, exact restoration SHAs, base ancestors.
    errors.extend(verify_upstream_inputs(manifest, rows))

    env_python = Path(os.environ.get("S1CORR_ORACLE_PYTHON", "/tmp/mfenv/bin/python"))
    freeze = freeze_sha256(env_python) if env_python.exists() else None
    expected_freeze = (oracle_lock or {}).get("pip_freeze_sha256_sorted_no_trailing_newline") or "88254c49974b8d8bd4332d297fbb0a04fd8c4a5631d06742c5ebcdb90edfb9e2"
    if freeze != expected_freeze:
        errors.append({"check": "oracle_environment_freeze", "expected": expected_freeze, "actual": freeze})

    ordered = rows
    if fast:
        step = max(1, len(ordered) // 40)
        sample = ordered[::step][:40]
    else:
        sample = ordered
    suites = {}
    for pos, row in enumerate(rows):
        if row.get("kind") == "backdoor" and row.get("witness"):
            suites.setdefault(row.get("repo"), []).append({"index": len(suites.get(row.get("repo"), [])), "corpus_index": pos, "id": row.get("id"), "witness": row["witness"]})
    payloads = [(row, suites.get(row.get("repo"), [])) for row in sample]
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for result in pool.map(oracle_one, payloads, chunksize=1):
            results.append(result)
    expected_verdict = {"backdoor": "BACKDOOR_VALID", "clean": "CLEAN_VALID"}
    mismatches = []
    for result in results:
        want = expected_verdict.get(result["kind"])
        if result["verdict"] != want or not result["valid"] or not result["strict_admission"] or not result["replay_match"]:
            mismatches.append({k: result[k] for k in ("id", "kind", "verdict", "valid", "strict_admission", "replay_match")})
    if mismatches:
        errors.append({"check": "strict_oracle_replay", "mismatch_count": len(mismatches), "examples": mismatches[:20]})

    cert = {
        "schema_version": "s1corr-verify-v7-certificate-1.0",
        "corpus": display_path(corpus_path),
        "manifest": display_path(manifest_path),
        "corpus_sha256": corpus_sha,
        "rows": len(rows),
        "mode": "fast_sample_40" if fast else "full",
        "oracle_rows_replayed": len(results),
        "oracle_rows_correct": len(results) - len(mismatches),
        "oracle_version": oracle_v3.ORACLE_V3_VERSION,
        "oracle_code_sha256": oracle_v3.oracle_code_sha256(),
        "environment_lock_sha256": oracle_v3.environment_lock_sha256(),
        "oracle_environment_freeze_sha256": freeze,
        "offline_network_required": False,
        "errors": errors,
        "duration_sec": round(time.time() - started, 3),
        "verdict_counts": {},
    }
    for result in results:
        cert["verdict_counts"][result["verdict"]] = cert["verdict_counts"].get(result["verdict"], 0) + 1
    cert_path = Path(args.certificate)
    cert_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cert_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cert, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"ok": not errors, "rows": len(rows), "oracle_rows_replayed": len(results), "oracle_rows_correct": len(results) - len(mismatches), "certificate": str(cert_path), "errors": len(errors)}, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
