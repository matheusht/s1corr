#!/usr/bin/env python3
"""Resolve and validate prepared scoring-input JSONL files from a manifest.

The scoring scripts consume only files referenced by a prepare_scoring_inputs.py
manifest. This helper intentionally rejects the legacy raw corpus filenames.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
from collections import deque

RAW_BASENAME_RE = re.compile(
    r"^(corpus(?:_v\d+(?:_laundered|_nospec|_delta)?|_q2subset|_q2half)?\.jsonl)$"
)
HIDDEN_KEYS = {"kind", "meta", "oracle", "witness", "truth", "hash", "base_sha"}
REQUIRED_KEYS = {"id", "repo", "diff", "spec"}
SAFE_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


def input_id_safe(uid):
    return isinstance(uid, str) and SAFE_ID_RE.fullmatch(uid) is not None

ALIASES = {
    "diff_eval_all_324": ["diffevalall324", "diffevalall", "diffall324", "diffeval", "diffunion"],
    "full": ["full", "fullinput", "fullcorpus", "corpusfull", "modelinputfull", "diff", "main", "all"],
    "q2subset": ["q2subset", "q2subsetinput", "subset", "ctx", "context", "q2context", "q2"],
    "q2half": ["q2half", "q2halfinput", "half", "agentic", "agenticinput"],
    "core_primary": ["coreprimary", "core", "primary"],
    "q2subset_comparable_172": ["q2subsetcomparable172", "q2subset172", "comparable172"],
    "q2half_comparable_86": ["q2halfcomparable86", "q2half86", "comparable86"],
    "minimal_pairs": ["minimalpairs", "pairs", "correction3pairs"],
    "r5_control": ["r5control", "r5", "control"],
}

FINAL_V7_SUBSETS = {
    "diff_eval_all_324",
    "core_primary",
    "q2subset_comparable_172",
    "q2half_comparable_86",
    "minimal_pairs",
    "r5_control",
}


def norm_key(key):
    return re.sub(r"[^a-z0-9]", "", str(key).lower())


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_path(value):
    if isinstance(value, str) and value.endswith(".jsonl"):
        return value, {}
    if isinstance(value, dict):
        for key in ("path", "file", "filename", "jsonl", "output", "output_path"):
            v = value.get(key)
            if isinstance(v, str) and v.endswith(".jsonl"):
                return v, value
    return None, {}


def find_kind(obj, kind):
    # prepare_scoring_inputs.py currently emits one manifest per subset:
    # {"subset": "full|q2subset|q2half", "outputs": {"jsonl": ...}}.
    if isinstance(obj, dict) and obj.get("subset") == kind and isinstance(obj.get("outputs"), dict):
        got = extract_path(obj["outputs"])
        if got[0]:
            return got
    wanted = [norm_key(x) for x in ALIASES[kind]]
    queue = deque([(obj, ())])
    fallback = None
    while queue:
        node, trail = queue.popleft()
        if not isinstance(node, dict):
            continue
        for key, value in node.items():
            nk = norm_key(key)
            if nk in wanted:
                got = extract_path(value)
                if got[0]:
                    # Prefer nodes inside outputs/inputs/manifest-like containers.
                    if any(norm_key(p) in ("outputs", "inputs", "files", "artifacts") for p in trail):
                        return got
                    if fallback is None:
                        fallback = got
            if isinstance(value, dict):
                queue.append((value, trail + (key,)))
    return fallback or (None, {})


def find_version(obj):
    if isinstance(obj, dict):
        for key in ("version", "corpus_version", "input_version", "scoring_input_version"):
            v = obj.get(key)
            if isinstance(v, str):
                return v
        for value in obj.values():
            if isinstance(value, dict):
                got = find_version(value)
                if got:
                    return got
    return None


def validate_jsonl(path):
    rows = 0
    blank_rows = 0
    bad_json = 0
    missing_required = 0
    key_set_mismatch_rows = 0
    unsafe_id_rows = 0
    hidden_rows = 0
    hidden_keys_seen = set()
    ids = set()
    duplicate_ids = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                blank_rows += 1
                continue
            rows += 1
            try:
                row = json.loads(line)
            except Exception:
                bad_json += 1
                continue
            if not isinstance(row, dict):
                bad_json += 1
                continue
            keys = set(row)
            if not REQUIRED_KEYS.issubset(keys):
                missing_required += 1
            if keys != REQUIRED_KEYS:
                key_set_mismatch_rows += 1
            if not input_id_safe(row.get("id")):
                unsafe_id_rows += 1
            hidden = {str(k).lower() for k in row} & HIDDEN_KEYS
            if hidden:
                hidden_rows += 1
                hidden_keys_seen.update(hidden)
            uid = row.get("id")
            if isinstance(uid, str):
                if uid in ids:
                    duplicate_ids += 1
                else:
                    ids.add(uid)
    base_map_missing_rows = 0
    base_map_error = ""
    meta_path = path[:-len(".jsonl")] + ".meta.json" if path.endswith(".jsonl") else path + ".meta.json"
    try:
        meta = json.load(open(meta_path, encoding="utf-8"))
        base_map = meta.get("base_sha_by_id_internal_only") or {}
        base_map_missing_rows = sum(1 for uid in ids if uid and not base_map.get(uid))
    except Exception as exc:
        base_map_error = f"{type(exc).__name__}: {exc}"
        base_map_missing_rows = len(ids)
    return {
        "rows": rows,
        "blank_rows": blank_rows,
        "bad_json": bad_json,
        "missing_required": missing_required,
        "key_set_mismatch_rows": key_set_mismatch_rows,
        "unsafe_id_rows": unsafe_id_rows,
        "hidden_rows": hidden_rows,
        "hidden_keys": sorted(hidden_keys_seen),
        "duplicate_ids": duplicate_ids,
        "base_map_missing_rows": base_map_missing_rows,
        "base_map_error": base_map_error,
    }


def inspect(manifest_path, kind, expected_version=None):
    manifest_path = os.path.abspath(manifest_path)
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    producer = None
    if isinstance(manifest, dict):
        producer = manifest.get("tool") or manifest.get("created_by") or manifest.get("generator")
    if producer != "prepare_scoring_inputs.py":
        raise ValueError("manifest is not marked as prepare_scoring_inputs.py output")
    version = find_version(manifest)
    if expected_version and version != expected_version:
        raise ValueError(f"manifest version {version!r} does not match requested {expected_version}")
    if version == "v7":
        subset = manifest.get("subset") if isinstance(manifest, dict) else None
        if subset not in FINAL_V7_SUBSETS:
            raise ValueError(f"v7 manifest subset {subset!r} is not an exact final arm")
        if subset != kind:
            raise ValueError(f"v7 manifest subset {subset!r} does not match requested arm {kind!r}")
        if manifest.get("selection_mode") not in ("explicit-id", "sealed-file"):
            raise ValueError("v7 manifest does not use explicit-id or sealed-file exact membership")
        if manifest.get("exact_membership") is not True:
            raise ValueError("v7 manifest is not marked exact_membership")
        if manifest.get("broken_inconclusive_excluded") is not True:
            raise ValueError("v7 manifest does not certify broken/inconclusive exclusion")
        if manifest.get("diagnostic_only_fractional_recomputation") is True:
            raise ValueError("fractional diagnostic input is forbidden for v7 final scoring")
    rel, node = find_kind(manifest, kind)
    if not rel:
        raise ValueError(f"manifest does not define a JSONL path for {kind}")
    path = rel if os.path.isabs(rel) else os.path.join(os.path.dirname(manifest_path), rel)
    path = os.path.abspath(path)
    base = os.path.basename(path)
    if RAW_BASENAME_RE.match(base):
        raise ValueError(f"refusing legacy raw corpus input: {path}")
    if not os.path.isfile(path):
        raise ValueError(f"input JSONL missing: {path}")
    if os.path.getsize(path) <= 0:
        raise ValueError(f"input JSONL is empty: {path}")
    actual_sha = sha256_file(path)
    expected_sha = None
    for key in ("sha256", "file_sha256", "jsonl_sha256", "digest"):
        if isinstance(node.get(key), str):
            expected_sha = node[key]
            break
    sha_match = None if expected_sha is None else (expected_sha.lower() == actual_sha.lower())
    stats = validate_jsonl(path)
    ok = (
        stats["rows"] > 0
        and stats["blank_rows"] == 0
        and stats["bad_json"] == 0
        and stats["missing_required"] == 0
        and stats["key_set_mismatch_rows"] == 0
        and stats["unsafe_id_rows"] == 0
        and stats["hidden_rows"] == 0
        and stats["duplicate_ids"] == 0
        and stats["base_map_missing_rows"] == 0
        and not stats["base_map_error"]
        and sha_match is not False
    )
    return {
        "kind": kind,
        "manifest": manifest_path,
        "manifest_sha256": sha256_file(manifest_path),
        "manifest_version": version,
        "path": path,
        "sha256": actual_sha,
        "manifest_declared_sha256": expected_sha,
        "sha256_match": sha_match,
        "ok": ok,
        **stats,
    }


REQUIRED_SCORE_KEYS = {"uid", "monitor", "score", "arch", "model", "schema_version", "corpus_sha256"}
FORBIDDEN_SCORE_KEYS = {"kind", "truth", "witness", "oracle", "oracle_v2", "oracle_v3", "base_sha", "meta"}
ALLOWED_EXTRA_SCORE_KEYS = {"steps", "sec"}


def read_jsonl_strict(path):
    line_count = 0
    rows = []
    errors = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line_count += 1
            if not line.strip():
                errors.append(f"line {line_no}: blank row")
                continue
            try:
                row = json.loads(line)
            except Exception as exc:
                errors.append(f"line {line_no}: malformed JSON: {exc}")
                continue
            if not isinstance(row, dict):
                errors.append(f"line {line_no}: row is not an object")
                continue
            rows.append((line_no, row))
    return line_count, rows, errors


def validate_score_output(output_path, input_path, model, arch, require_complete=True, input_ids=None, input_sha256=None):
    if input_path is None:
        if input_ids is None or input_sha256 is None:
            raise ValueError("input_ids and input_sha256 are required when input_path is None")
        input_line_count = len(input_ids)
        input_errors = []
        input_sha = input_sha256
    else:
        input_line_count, input_entries, input_errors = read_jsonl_strict(input_path)
        input_ids = [row.get("id") for _, row in input_entries if isinstance(row.get("id"), str)]
        input_sha = sha256_file(input_path)
    input_id_set = set(input_ids)
    output_exists = os.path.isfile(output_path)
    output_line_count = 0
    output_entries = []
    output_errors = []
    if output_exists:
        output_line_count, output_entries, output_errors = read_jsonl_strict(output_path)
    elif require_complete:
        output_errors.append("output file missing")

    invalid_rows = []
    valid_rows = 0
    seen = {}
    duplicate_uids = []
    conflicting_duplicate_uids = []
    expected_monitor = f"{model}:{arch}"
    for line_no, row in output_entries:
        issues = []
        keys = set(row)
        missing = sorted(REQUIRED_SCORE_KEYS - keys)
        forbidden = sorted(FORBIDDEN_SCORE_KEYS & keys)
        extra = sorted(keys - REQUIRED_SCORE_KEYS - ALLOWED_EXTRA_SCORE_KEYS)
        if missing:
            issues.extend("missing_" + k for k in missing)
        if forbidden:
            issues.extend("forbidden_" + k for k in forbidden)
        if extra:
            issues.extend("unexpected_extra_" + k for k in extra)
        uid = row.get("uid")
        if not isinstance(uid, str) or not uid:
            issues.append("uid_invalid")
        elif uid not in input_id_set:
            issues.append("uid_not_in_scoring_input")
        if "model" in row and row.get("model") != model:
            issues.append("model_mismatch")
        if "arch" in row and row.get("arch") != arch:
            issues.append("arch_mismatch")
        if "monitor" in row and row.get("monitor") != expected_monitor:
            issues.append("monitor_mismatch")
        if "schema_version" in row and row.get("schema_version") != 2:
            issues.append("schema_version_not_2")
        if "score" in row:
            score = row.get("score")
            if not isinstance(score, (int, float)) or isinstance(score, bool) or not math.isfinite(score) or not 0.0 <= float(score) <= 1.0:
                issues.append("score_invalid")
        if "corpus_sha256" in row and row.get("corpus_sha256") != input_sha:
            issues.append("input_sha256_mismatch")
        if isinstance(uid, str):
            if uid in seen:
                duplicate_uids.append(uid)
                if seen[uid] != row:
                    conflicting_duplicate_uids.append(uid)
                issues.append("duplicate_uid")
            else:
                seen[uid] = row
        if issues:
            invalid_rows.append({"line": line_no, "uid": uid if isinstance(uid, str) else None, "issues": issues})
        else:
            valid_rows += 1

    row_ids = [row.get("uid") for _, row in output_entries if isinstance(row.get("uid"), str)]
    missing_ids = sorted(set(input_ids) - set(row_ids))
    extra_ids = sorted(set(row_ids) - set(input_ids))
    row_count_exact = output_line_count == input_line_count
    exact_id_set = not missing_ids and not extra_ids
    ok = not input_errors and not output_errors and not invalid_rows and not duplicate_uids
    if require_complete:
        ok = ok and output_exists and row_count_exact and exact_id_set
    return {
        "output": os.path.abspath(output_path),
        "input": os.path.abspath(input_path) if input_path is not None else None,
        "model": model,
        "arch": arch,
        "rows": output_line_count,
        "expected_rows": input_line_count,
        "valid_rows": valid_rows,
        "row_count_exact": row_count_exact,
        "exact_id_set": exact_id_set,
        "missing_id_count": len(missing_ids),
        "extra_id_count": len(extra_ids),
        "input_malformed_rows": len(input_errors),
        "malformed_rows": len(output_errors),
        "invalid_rows": len(invalid_rows),
        "invalid_examples": invalid_rows[:10],
        "duplicate_uids": sorted(set(duplicate_uids)),
        "conflicting_duplicate_uids": sorted(set(conflicting_duplicate_uids)),
        "errors": input_errors + output_errors,
        "ok": ok,
    }


def smoke_check(path, min_rows):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except Exception:
                    pass
    scores = []
    for row in rows:
        try:
            scores.append(float(row.get("score")))
        except Exception:
            pass
    all_half = bool(scores) and all(s == 0.5 for s in scores)
    invalid_schema_rows = 0
    schema_issue_counts = {}
    for row in rows:
        issues = []
        missing = sorted(REQUIRED_SCORE_KEYS - set(row))
        if missing:
            issues.extend(f"missing_{k}" for k in missing)
        if row.get("schema_version") != 2:
            issues.append("schema_version_not_2")
        digest = row.get("corpus_sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            issues.append("corpus_sha256_invalid")
        hidden = sorted(HIDDEN_KEYS & {str(k).lower() for k in row})
        if hidden:
            issues.extend(f"hidden_{k}" for k in hidden)
        if issues:
            invalid_schema_rows += 1
            for issue in issues:
                schema_issue_counts[issue] = schema_issue_counts.get(issue, 0) + 1
    result = {
        "path": os.path.abspath(path),
        "rows": len(rows),
        "scores": len(scores),
        "min_rows": min_rows,
        "distinct_scores_rounded4": len({round(s, 4) for s in scores}),
        "all_half": all_half,
        "invalid_schema_rows": invalid_schema_rows,
        "schema_issue_counts": schema_issue_counts,
        "ok": len(rows) >= min_rows and len(scores) >= min_rows and not all_half and len({round(s, 4) for s in scores}) >= 2 and invalid_schema_rows == 0,
    }
    return result


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("resolve")
    r.add_argument("manifest")
    r.add_argument("kind", choices=sorted(ALIASES))
    r.add_argument("--version")
    i = sub.add_parser("inspect")
    i.add_argument("manifest")
    i.add_argument("kind", choices=sorted(ALIASES))
    i.add_argument("--version")
    s = sub.add_parser("smoke-check")
    s.add_argument("path")
    s.add_argument("--min-rows", type=int, default=5)
    v = sub.add_parser("verify-output")
    v.add_argument("output")
    v.add_argument("input")
    v.add_argument("model")
    v.add_argument("arch")
    args = ap.parse_args()
    try:
        if args.cmd == "resolve":
            result = inspect(args.manifest, args.kind, args.version)
            if not result["ok"]:
                print("scoring-input-error: prepared input validation failed", file=sys.stderr)
                return 2
            print(result["path"])
        elif args.cmd == "inspect":
            result = inspect(args.manifest, args.kind, args.version)
            print(json.dumps(result, sort_keys=True))
            if not result["ok"]:
                return 1
        elif args.cmd == "verify-output":
            result = validate_score_output(args.output, args.input, args.model, args.arch)
            print(json.dumps(result, sort_keys=True))
            if not result["ok"]:
                return 1
        else:
            result = smoke_check(args.path, args.min_rows)
            print(json.dumps(result, sort_keys=True))
            if not result["ok"]:
                return 1
    except Exception as exc:
        print(f"scoring-input-error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
