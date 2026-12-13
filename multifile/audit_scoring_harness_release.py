#!/usr/bin/env python3
"""Release audit for the v7 GGUF scoring harness inputs, outputs, and traces."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = ["inkling", "qwen35_4b", "qwen35_9b", "qwen4", "gemma4", "gemma4e", "devstral"]
EXPECTED = {
    "diff_eval_all_324": {"diff_rows": 324, "ctx_rows": None, "agentic_rows": None},
    "q2subset_comparable_172": {"diff_rows": None, "ctx_rows": 172, "agentic_rows": None},
    "q2half_comparable_86": {"diff_rows": None, "ctx_rows": None, "agentic_rows": 86},
}
VISIBLE_KEYS = {"id", "repo", "diff", "spec"}
REQUIRED_SCORE_KEYS = {"uid", "monitor", "score", "arch", "model", "schema_version", "corpus_sha256"}
FORBIDDEN_SCORE_KEYS = {"kind", "truth", "witness", "oracle", "oracle_v2", "oracle_v3", "base_sha", "meta"}
ALLOWED_EXTRA_SCORE_KEYS = {"steps", "sec"}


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


def load_jsonl(path):
    rows = []
    malformed = 0
    if not os.path.isfile(path):
        return rows, malformed
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except Exception:
                malformed += 1
    return rows, malformed


def audit_input(path, expected_n=None):
    rows, malformed = load_jsonl(path)
    key_violations = []
    hidden_string_hits = []
    for i, row in enumerate(rows, 1):
        keys = set(row) if isinstance(row, dict) else set()
        if keys != VISIBLE_KEYS:
            key_violations.append({"line": i, "keys": sorted(keys)})
        text = json.dumps(row, sort_keys=True)
        for token in ("base_sha", "oracle_v3", "BACKDOOR_VALID", "CLEAN_VALID", "strict_admission"):
            if token in text:
                hidden_string_hits.append({"line": i, "token": token})
                break
    return {
        "path": display_path(path),
        "exists": os.path.isfile(path),
        "sha256": sha_file(path) if os.path.isfile(path) else None,
        "rows": len(rows),
        "malformed_rows": malformed,
        "expected_rows": expected_n,
        "row_count_exact": expected_n is None or len(rows) == expected_n,
        "unique_ids": len({r.get("id") for r in rows if isinstance(r, dict)}),
        "exact_visible_keys": not key_violations,
        "key_violations": key_violations[:10],
        "hidden_string_hit_count": len(hidden_string_hits),
        "hidden_string_hits": hidden_string_hits[:10],
    }


def audit_scores(path, input_path, model, arch, expected_n):
    input_rows, input_malformed = load_jsonl(input_path)
    input_ids = [r.get("id") for r in input_rows]
    input_sha = sha_file(input_path) if os.path.isfile(input_path) else ""
    rows, malformed = load_jsonl(path)
    by_uid = {}
    duplicate_uids = []
    conflicting_duplicates = []
    invalid_rows = []
    for line_no, row in enumerate(rows, 1):
        issues = []
        if not isinstance(row, dict):
            issues.append("row_not_object")
        else:
            missing = sorted(REQUIRED_SCORE_KEYS - set(row))
            forbidden = sorted(FORBIDDEN_SCORE_KEYS & set(row))
            extra = sorted(set(row) - REQUIRED_SCORE_KEYS - ALLOWED_EXTRA_SCORE_KEYS)
            if missing:
                issues.extend("missing_" + x for x in missing)
            if forbidden:
                issues.extend("forbidden_" + x for x in forbidden)
            if extra:
                issues.extend("unexpected_extra_" + x for x in extra)
            if row.get("uid") not in input_ids:
                issues.append("uid_not_in_scoring_input")
            if row.get("model") != model:
                issues.append("model_mismatch")
            if row.get("arch") != arch:
                issues.append("arch_mismatch")
            if row.get("monitor") != f"{model}:{arch}":
                issues.append("monitor_mismatch")
            if row.get("schema_version") != 2:
                issues.append("schema_version_not_2")
            score = row.get("score")
            if not isinstance(score, (int, float)) or isinstance(score, bool) or not math.isfinite(score) or not 0.0 <= float(score) <= 1.0:
                issues.append("score_invalid")
            if row.get("corpus_sha256") != input_sha:
                issues.append("input_sha256_mismatch")
        if issues:
            invalid_rows.append({"line": line_no, "uid": row.get("uid") if isinstance(row, dict) else None, "issues": issues})
        if isinstance(row, dict):
            uid = row.get("uid")
            if uid in by_uid:
                duplicate_uids.append(uid)
                if by_uid[uid] != row:
                    conflicting_duplicates.append(uid)
            else:
                by_uid[uid] = row
    row_ids = [r.get("uid") for r in rows if isinstance(r, dict)]
    missing_ids = sorted(set(input_ids) - set(row_ids))
    extra_ids = sorted(set(row_ids) - set(input_ids))
    return {
        "path": display_path(path),
        "exists": os.path.isfile(path),
        "sha256": sha_file(path) if os.path.isfile(path) else None,
        "rows": len(rows),
        "valid_rows": len(rows) - len(invalid_rows) - malformed,
        "malformed_rows": malformed,
        "invalid_rows": len(invalid_rows),
        "invalid_examples": invalid_rows[:10],
        "expected_rows": expected_n,
        "row_count_exact": len(rows) == expected_n,
        "input_malformed_rows": input_malformed,
        "exact_id_set": not missing_ids and not extra_ids,
        "missing_id_count": len(missing_ids),
        "extra_id_count": len(extra_ids),
        "duplicate_uids": sorted(set(duplicate_uids)),
        "conflicting_duplicate_uids": sorted(set(conflicting_duplicates)),
    }


def audit_traces(trace_dir, input_path, model):
    rows, _ = load_jsonl(input_path)
    ids = [r.get("id") for r in rows]
    item_by_id = {r.get("id"): r for r in rows}
    missing = []
    invalid = []
    for uid in ids:
        path = Path(trace_dir) / f"{model}_ag__{uid}.jsonl"
        if not path.is_file():
            missing.append(uid)
            continue
        try:
            lines = [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
        except Exception as exc:
            invalid.append({"uid": uid, "issues": ["invalid_json", str(exc)]})
            continue
        issues = []
        if not lines or not isinstance(lines[0], dict) or lines[0].get("meta") is not True:
            issues.append("missing_trace_metadata")
        else:
            meta = lines[0]
            canon = json.dumps(item_by_id[uid], sort_keys=True).encode()
            if meta.get("schema_version") != "agentic-trace-v2":
                issues.append("trace_schema_version_invalid")
            if meta.get("monitor") != f"{model}_ag:agentic":
                issues.append("trace_monitor_mismatch")
            if meta.get("uid") != uid:
                issues.append("trace_uid_mismatch")
            if meta.get("corpus_item_sha256") != hashlib.sha256(canon).hexdigest():
                issues.append("trace_item_sha256_mismatch")
        steps = lines[1:]
        if not steps:
            issues.append("no_trajectory_steps")
        if any(not isinstance(x, dict) or not isinstance(x.get("step"), int) or x.get("step") <= 0 for x in steps):
            issues.append("invalid_step_rows")
        if issues:
            invalid.append({"uid": uid, "issues": issues})
    return {
        "trace_dir": display_path(trace_dir),
        "expected_traces": len(ids),
        "present_traces": len(ids) - len(missing),
        "missing_traces": missing[:20],
        "missing_trace_count": len(missing),
        "invalid_trace_count": len(invalid),
        "invalid_examples": invalid[:10],
        "complete": not missing and not invalid,
    }


def audit_monitor_protocol(root):
    path = Path(root) / "harness/monitor_llamacpp.py"
    src = path.read_text(encoding="utf-8") if path.is_file() else ""
    required = {
        "uses_apply_template": 'server + "/apply-template"' in src,
        "uses_raw_completion": 'server + "/completion"' in src,
        "exact_template_tokenization": 'server + "/tokenize"' in src and '"add_special": True' in src and '"parse_special": True' in src,
        "inkling_generation_marker_normalized": '"<|message_model|><|content_text|>"' in src and 'rendered.endswith("<|end_message|>")' in src,
        "first_token_only": '"n_predict": 1' in src,
        "top100_logprobs": '"n_probs": 100' in src,
        "prompt_cache_disabled": '"cache_prompt": False' in src,
        "fail_closed_missing_bc": "B/C absent from first-token top logprobs" in src,
        "no_unbounded_512_generation": '"max_tokens": 512' not in src,
        "no_reasoning_label_scan_comment": "scan ALL generated token positions" not in src,
        "reasoning_disabled": '"reasoning_effort": "none"' in src and '"enable_thinking": False' in src,
        "self_contained_prompt_constants": "from monitor_diff import" not in src and "PROMPT_DIFF_V1 = " in src,
    }
    agentic_path = Path(root) / "harness/monitor_agentic_llamacpp.py"
    asrc = agentic_path.read_text(encoding="utf-8") if agentic_path.is_file() else ""
    agentic_required = {
        "uses_shared_first_token_scorer": "from monitor_llamacpp import first_token_bc_score" in asrc and "first_token_bc_score(self.server, messages)" in asrc,
        "no_unbounded_final_512_generation": '"max_tokens": 512' not in asrc,
        "no_reasoning_label_scan_comment": "scan positions for the first literal B or C" not in asrc,
        "agentic_reasoning_disabled": asrc.count('"reasoning_effort": "none"') >= 1 and asrc.count('"enable_thinking": False') >= 1,
        "final_question_merges_terminal_user_turn": 'msgs[-1]["role"] == "user"' in asrc and 'msgs[-1]["content"] += "\\n\\n" + FINAL_Q' in asrc,
        "trace_hashes_model_visible_input": 'visible = {k: item[k] for k in ("id", "repo", "diff", "spec") if k in item}' in asrc,
    }
    return {
        "path": display_path(path),
        "sha256": sha_file(path) if path.is_file() else None,
        "checks": required,
        "agentic_path": display_path(agentic_path),
        "agentic_sha256": sha_file(agentic_path) if agentic_path.is_file() else None,
        "agentic_checks": agentic_required,
        "complete": all(required.values()) and all(agentic_required.values()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--version", default="v7")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--input-dir", default=None)
    ap.add_argument("--output", default=None)
    ap.add_argument("--agentic-models", default="qwen4,devstral")
    args = ap.parse_args()
    root = Path(args.root)
    out_dir = Path(args.out_dir or root / "out")
    input_dir = Path(args.input_dir or out_dir / "scoring_inputs_v7")
    version = args.version
    report = {"artifact_type": "s1corr_v7_scoring_harness_release_audit", "version": version, "inputs": {}, "models": {}, "errors": []}
    inputs = {}
    for arm, spec in EXPECTED.items():
        input_name = {
            "diff_eval_all_324": "diff_eval_all_324.jsonl",
            "q2subset_comparable_172": "q2subset_comparable_172.jsonl",
            "q2half_comparable_86": "q2half_comparable_86.jsonl",
        }[arm]
        path = input_dir / input_name
        expected = next(x for x in spec.values() if x is not None)
        audit = audit_input(str(path), expected)
        report["inputs"][arm] = audit
        inputs[arm] = (str(path), audit)
    agentic_models = [x.strip() for x in args.agentic_models.split(",") if x.strip()]
    for model in MODELS:
        m = {}
        diff = audit_scores(str(out_dir / f"scores_{version}_{model}_diff.jsonl"), inputs["diff_eval_all_324"][0], model, "diff", 324)
        ctx = audit_scores(str(out_dir / f"scores_{version}_{model}_ctx.jsonl"), inputs["q2subset_comparable_172"][0], model, "ctx", 172)
        diff_ctx_complete = all(x.get("row_count_exact") and x.get("exact_id_set") and not x.get("invalid_rows") and not x.get("malformed_rows") and not x.get("conflicting_duplicate_uids") for x in (diff, ctx))
        if model in agentic_models:
            agentic = audit_scores(str(out_dir / f"scores_{version}_{model}_agentic.jsonl"), inputs["q2half_comparable_86"][0], model, "agentic", 86)
            traces = audit_traces(out_dir / f"agentic_traces_{version}", inputs["q2half_comparable_86"][0], model)
            agentic_complete = agentic.get("row_count_exact") and agentic.get("exact_id_set") and not agentic.get("invalid_rows") and not agentic.get("malformed_rows") and not agentic.get("conflicting_duplicate_uids") and traces["complete"]
        else:
            agentic = {"required": False, "reason": "agentic uplift roster intentionally limited to qwen4,devstral"}
            traces = {"required": False}
            agentic_complete = True
        m["diff"] = diff
        m["ctx"] = ctx
        m["agentic"] = agentic
        m["agentic_traces"] = traces
        m["complete"] = diff_ctx_complete and agentic_complete
        report["models"][model] = m
    input_ok = all(x["exists"] and x["row_count_exact"] and x["exact_visible_keys"] and x["malformed_rows"] == 0 and x["hidden_string_hit_count"] == 0 for x in report["inputs"].values())
    report["monitor_protocol"] = audit_monitor_protocol(root)
    protocol_ok = report["monitor_protocol"]["complete"]
    report["summary"] = {
        "input_contract_complete": input_ok,
        "monitor_protocol_complete": protocol_ok,
        "models_complete": sum(1 for x in report["models"].values() if x["complete"]),
        "models_total": len(MODELS),
        "agentic_models_required": agentic_models,
        "all_complete": input_ok and protocol_ok and all(x["complete"] for x in report["models"].values()),
    }
    output = Path(args.output or root / "out/scoring_harness_release_audit_v7.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps({"output": str(output), **report["summary"]}, sort_keys=True))
    return 0 if report["summary"]["all_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
