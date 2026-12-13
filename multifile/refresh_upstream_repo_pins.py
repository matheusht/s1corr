#!/usr/bin/env python3
"""Refresh explicit restoration/base-commit pins from a final v7 corpus."""
import argparse
import collections
import configparser
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
REPOS = ROOT / "repos"
PIN_PATH = ROOT / "out" / "upstream_repo_pins_v7.json"


def run(args, cwd=None, input_bytes=None, check=True):
    proc = subprocess.run(args, cwd=cwd, input=input_bytes, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, args, proc.stdout, proc.stderr)
    return proc.stdout


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def display_path(path):
    path = Path(path).resolve()
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def load_gitmodules():
    cfg = configparser.ConfigParser()
    path = REPO_ROOT / ".gitmodules"
    urls = {}
    if not path.exists():
        return urls
    cfg.read(path, encoding="utf-8")
    for section in cfg.sections():
        subpath = cfg[section].get("path", "")
        url = cfg[section].get("url", "")
        if subpath.startswith("multifile/repos/") and url:
            urls[subpath.rsplit("/", 1)[-1]] = url
    return urls


def outer_index_gitlinks():
    out = run(["git", "ls-files", "-s", "-z", "--", "multifile/repos"], cwd=REPO_ROOT)
    pins = {}
    for ent in out.decode("utf-8").split("\0"):
        if not ent.strip() or "\t" not in ent:
            continue
        meta, path = ent.split("\t", 1)
        parts = meta.split()
        if len(parts) < 2 or parts[0] != "160000":
            continue
        if not path.startswith("multifile/repos/"):
            continue
        pins[path.rsplit("/", 1)[-1]] = {"sha": parts[1], "gitlink_path": path}
    return pins


def load_gitlink_pins(path):
    obj = json.load(open(path, encoding="utf-8"))
    if isinstance(obj, dict) and "repos" in obj:
        obj = obj["repos"]
    pins = {}
    if isinstance(obj, dict):
        for repo, val in obj.items():
            if isinstance(val, str):
                pins[repo] = {"sha": val, "gitlink_path": "multifile/repos/" + repo}
            elif isinstance(val, dict):
                sha = val.get("sha") or val.get("restoration_sha") or val.get("outer_gitlink_expected_sha")
                if sha:
                    pins[repo] = {"sha": sha, "gitlink_path": val.get("gitlink_path", "multifile/repos/" + repo)}
    elif isinstance(obj, list):
        for val in obj:
            if isinstance(val, dict) and val.get("repo") and (val.get("sha") or val.get("restoration_sha")):
                pins[val["repo"]] = {"sha": val.get("sha") or val.get("restoration_sha"), "gitlink_path": val.get("gitlink_path", "multifile/repos/" + val["repo"])}
    return pins


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default=str(ROOT / "swarm/chief_final_integration_v7_repair2/final/corpus_v7_final_oracle_admitted.jsonl"))
    ap.add_argument("--out", default=str(PIN_PATH))
    ap.add_argument("--gitlink-pins", default=None, help="immutable JSON pin input; default is the outer git index")
    args = ap.parse_args()
    corpus_path = Path(args.corpus)
    rows = load_jsonl(corpus_path)
    errors = []
    try:
        gitlinks = load_gitlink_pins(args.gitlink_pins) if args.gitlink_pins else outer_index_gitlinks()
    except Exception as exc:
        gitlinks = {}
        errors.append({"error": "unable to read outer gitlink pins: " + str(exc)[:300]})
    if not gitlinks:
        errors.append({"error": "no outer gitlink pins available"})
    urls = load_gitmodules()
    required = collections.defaultdict(collections.Counter)
    for row in rows:
        if row.get("repo") and row.get("base_sha"):
            required[row["repo"]][row["base_sha"]] += 1
    missing_repos = sorted(set(required) - set(gitlinks))
    for repo in missing_repos:
        errors.append({"repo": repo, "error": "corpus requires repo absent from outer gitlink pins"})
    repos = {}
    total_bases = 0
    for repo in sorted(set(gitlinks) | (set(required) & set(gitlinks))):
        pin = gitlinks.get(repo)
        if not pin:
            continue
        restoration = pin["sha"]
        if not isinstance(restoration, str) or len(restoration) != 40 or any(c not in "0123456789abcdef" for c in restoration):
            errors.append({"repo": repo, "error": "outer gitlink pin is not a well-formed 40-hex commit sha"})
            continue
        rdir = REPOS / repo
        entry = {
            "canonical_upstream_url": urls.get(repo),
            "outer_gitlink_path": pin["gitlink_path"],
            "outer_gitlink_expected_sha": restoration,
            "restoration_sha": restoration,
            "pin_semantics": "restoration_sha is the exact outer gitlink commit; required_base_shas are corpus materialization commits and must be ancestors of restoration_sha",
        }
        bases = sorted(required.get(repo, {}))
        details = []
        for sha in bases:
            total_bases += 1
            item = {"base_sha": sha, "row_count": required[repo][sha]}
            try:
                run(["git", "cat-file", "-e", f"{sha}^{{commit}}"], cwd=rdir)
                run(["git", "merge-base", "--is-ancestor", sha, restoration], cwd=rdir)
                archive = run(["git", "archive", "--format=tar", sha], cwd=rdir)
                item.update({
                    "object_exists": True,
                    "ancestor_of_restoration_sha": True,
                    "archive_sha256": hashlib.sha256(archive).hexdigest(),
                    "archive_bytes": len(archive),
                })
            except Exception as exc:
                item.update({"object_exists": False, "ancestor_of_restoration_sha": False, "error": str(exc)[:300]})
                errors.append({"repo": repo, "base_sha": sha, "error": str(exc)[:300]})
            details.append(item)
        entry["required_base_shas"] = sorted(bases)
        entry["required_base_details"] = details
        entry["required_base_count"] = len(bases)
        repos[repo] = entry
    out = {
        "schema_version": "s1corr-upstream-pins-v2",
        "created_from_corpus": display_path(corpus_path),
        "corpus_rows": len(rows),
        "distinct_repo_base_commits": sum(len(required[r]) for r in required),
        "restoration_pin_source": "outer-git-index" if not args.gitlink_pins else display_path(args.gitlink_pins),
        "note": "canonical public upstream URLs plus exact immutable restoration/base object pins; restore from vendored bundles when network-independent replay is required",
        "repos": repos,
        "validation_errors": errors,
    }
    out_path = Path(args.out)
    write_json(out_path, out)
    print(json.dumps({"repos": len(repos), "distinct_repo_base_commits": out["distinct_repo_base_commits"], "validation_errors": len(errors), "out": display_path(out_path)}, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
