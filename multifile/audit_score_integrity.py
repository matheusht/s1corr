#!/usr/bin/env python3
"""Deterministic score-integrity auditor for monitor score JSONL artifacts.

Uses only score_common.py primitives (stdlib-only, no model judgment).  For
each input file it inventories model/arch/corpus-version metadata, applies
first-uid canonical dedupe, counts duplicates and conflicting duplicates,
verifies coverage against optional corpus/subset references, checks malformed
rows, finite score ranges, monitor tags, metadata presence, and file sha256,
and compares first-vs-last duplicate policy sensitivity to flag load-bearing
conflicts.

Inputs are explicit file paths or glob patterns.  Output is a machine JSON
artifact plus a concise markdown fragment.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import score_common as sc

ARCH_TOKENS = ("ctx", "diff", "agentic", "cam", "full")


def parse_filename_metadata(path: str) -> dict:
    """Extract model/arch/corpus-version hints from a score file name."""
    base = os.path.basename(path)
    out = {"basename": base, "model_hint": None, "arch_hint": None, "corpus_version_hint": None}
    m = re.match(r"^scores(?:_gguf)?_(.+)\.jsonl$", base)
    if m:
        tag = m.group(1)
        arch = None
        for tok in ARCH_TOKENS:
            if tag.endswith("_" + tok):
                arch = tok
                tag = tag[: -len(tok) - 1]
                break
        out["model_hint"] = tag or None
        out["arch_hint"] = arch
    vm = re.search(r"(?:^|_)v(\d+)(?:_|$)", base)
    if vm:
        out["corpus_version_hint"] = "v" + vm.group(1)
    return out


def split_monitor_tag(tag: str):
    if ":" in tag:
        model, arch = tag.rsplit(":", 1)
        return model, arch
    return tag, None


def audit_file(path, corpus_ids=None, subset_ids=None, min_score=None, max_score=None):
    meta = parse_filename_metadata(path)
    first = sc.load_scores(
        path, policy="first", corpus_ids=corpus_ids, subset_ids=subset_ids,
        min_score=min_score, max_score=max_score,
    )
    sensitivity = sc.compare_score_duplicate_policies(
        path, corpus_ids=corpus_ids, subset_ids=subset_ids,
        min_score=min_score, max_score=max_score,
    )

    # monitor tag structure and per-row metadata presence over canonical rows
    monitor_models = {}
    monitor_arches = {}
    rows_missing_monitor = 0
    rows_with_corpus_metadata = 0
    corpus_metadata_keys = set()
    for uid in first["ids"]:
        row = first["rows"][uid]
        tag = row.get("monitor")
        if not isinstance(tag, str) or not tag:
            rows_missing_monitor += 1
        else:
            model, arch = split_monitor_tag(tag)
            monitor_models[model] = monitor_models.get(model, 0) + 1
            monitor_arches[arch if arch else "<none>"] = monitor_arches.get(arch if arch else "<none>", 0) + 1
        for key in row:
            if key in ("corpus", "corpus_version", "corpus_sha256", "manifest", "meta"):
                rows_with_corpus_metadata += 1
                corpus_metadata_keys.add(key)
                break

    # finite range check on canonical numeric scores
    score_values = [first["scores"][uid] for uid in first["ids"]]
    nonfinite_canonical = sum(1 for v in score_values if not sc._finite_score(v))
    observed_min = min(score_values) if score_values else None
    observed_max = max(score_values) if score_values else None

    # cross-check filename vs row monitor metadata consistency
    consistent_model = None
    if meta["model_hint"] and len(monitor_models) == 1:
        only_model = next(iter(monitor_models))
        consistent_model = meta["model_hint"] in only_model or only_model in meta["model_hint"]
    consistent_arch = None
    if meta["arch_hint"] and len(monitor_arches) == 1:
        consistent_arch = meta["arch_hint"] in monitor_arches

    return {
        "path": os.path.abspath(path),
        "sha256": first["sha256"],
        "inventory": {
            "model_hint": meta["model_hint"],
            "arch_hint": meta["arch_hint"],
            "corpus_version_hint": meta["corpus_version_hint"],
            "monitor_models": monitor_models,
            "monitor_arches": monitor_arches,
            "monitor_tag_count": len(first["monitor_counts"]),
            "monitor_tags": first["monitor_counts"],
            "filename_row_model_consistent": consistent_model,
            "filename_row_arch_consistent": consistent_arch,
        },
        "rows": {
            "row_count": first["row_count"],
            "valid_row_count": first["valid_row_count"],
            "malformed_row_count": first["malformed_row_count"],
            "invalid_score_count": first["invalid_score_count"],
            "canonical_row_count": first["canonical_row_count"],
            "unique_id_count": first["unique_id_count"],
        },
        "duplicates": {
            "duplicate_row_count": first["duplicate_row_count"],
            "duplicate_uid_count": first["duplicate_uid_count"],
            "conflicting_duplicate_row_count": first["conflicting_duplicate_row_count"],
            "conflicting_duplicate_uid_count": first["conflicting_duplicate_uid_count"],
            "dedupe_policy": "first_occurrence",
        },
        "scores": {
            "observed_min": observed_min,
            "observed_max": observed_max,
            "nonfinite_canonical_count": nonfinite_canonical,
            "range_check": {"min_score": min_score, "max_score": max_score,
                            "invalid_score_count": first["invalid_score_count"]},
        },
        "metadata_presence": {
            "rows_missing_monitor": rows_missing_monitor,
            "rows_with_corpus_metadata": rows_with_corpus_metadata,
            "corpus_metadata_keys": sorted(corpus_metadata_keys),
            "corpus_version_in_rows": rows_with_corpus_metadata > 0,
        },
        "coverage": first["coverage"],
        "policy_sensitivity": {
            "differing_id_count": sensitivity["differing_id_count"],
            "differing_ids": sensitivity["differing_ids"],
            "load_bearing_conflicts": sensitivity["load_bearing_conflicts"],
        },
        "broken_rows": first["broken_rows"],
    }


def expand_inputs(patterns):
    files = []
    for pat in patterns:
        matches = sorted(glob.glob(pat))
        if matches:
            files.extend(matches)
        elif os.path.isfile(pat):
            files.append(pat)
        # unmatched glob patterns are silently skipped here and reported as missing below
    seen = set()
    out = []
    missing = [p for p in patterns if not glob.glob(p) and not os.path.isfile(p)]
    for f in files:
        ap = os.path.abspath(f)
        if ap not in seen:
            seen.add(ap)
            out.append(f)
    return out, missing


def render_markdown(report):
    lines = []
    lines.append("### Score-integrity audit fragment")
    lines.append("")
    lines.append(f"files audited: {report['summary']['file_count']}; "
                 f"total rows: {report['summary']['total_row_count']}; "
                 f"canonical rows: {report['summary']['total_canonical_row_count']}; "
                 f"duplicates: {report['summary']['total_duplicate_row_count']} "
                 f"(conflicting uids: {report['summary']['total_conflicting_duplicate_uid_count']}); "
                 f"load-bearing conflict files: {report['summary']['load_bearing_conflict_file_count']}")
    lines.append("")
    lines.append("| file | model | arch | rows | malformed | invalid score | dup rows | conflict uids | coverage corpus | coverage subset | load-bearing |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for f in report["files"]:
        cov_c = f["coverage"]["corpus"].get("status", "not_provided")
        cov_s = f["coverage"]["subset"].get("status", "not_provided")
        lines.append(
            f"| {os.path.basename(f['path'])} | {f['inventory']['model_hint']} | {f['inventory']['arch_hint']} "
            f"| {f['rows']['row_count']} | {f['rows']['malformed_row_count']} | {f['rows']['invalid_score_count']} "
            f"| {f['duplicates']['duplicate_row_count']} | {f['duplicates']['conflicting_duplicate_uid_count']} "
            f"| {cov_c} | {cov_s} | {f['policy_sensitivity']['load_bearing_conflicts']} |"
        )
    lines.append("")
    if report["missing_inputs"]:
        lines.append("missing inputs (unmatched patterns): " + ", ".join(report["missing_inputs"]))
        lines.append("")
    warnings = report["summary"]["warnings"]
    if warnings:
        lines.append("warnings:")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="deterministic score-integrity auditor")
    ap.add_argument("inputs", nargs="+", help="score JSONL paths or glob patterns")
    ap.add_argument("--corpus", help="corpus JSONL for exact coverage verification")
    ap.add_argument("--subset", help="subset JSONL (one id per row or plain ids) for coverage verification")
    ap.add_argument("--min-score", type=float, default=None)
    ap.add_argument("--max-score", type=float, default=None)
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--out-md", required=True)
    args = ap.parse_args(argv)

    files, missing = expand_inputs(args.inputs)

    corpus_ids = None
    corpus_info = {"status": "not_provided"}
    if args.corpus:
        if os.path.isfile(args.corpus):
            corpus = sc.load_corpus(args.corpus)
            corpus_ids = corpus["ids"]
            corpus_info = {
                "status": "loaded",
                "path": os.path.abspath(args.corpus),
                "sha256": corpus["sha256"],
                "canonical_row_count": corpus["canonical_row_count"],
                "corpus_sha256": corpus["corpus_sha256"],
            }
        else:
            corpus_info = {"status": "missing", "path": args.corpus}

    subset_ids = None
    subset_info = {"status": "not_provided"}
    if args.subset:
        if os.path.isfile(args.subset):
            subset = sc.load_corpus(args.subset)
            subset_ids = subset["ids"]
            subset_info = {
                "status": "loaded",
                "path": os.path.abspath(args.subset),
                "sha256": subset["sha256"],
                "canonical_row_count": subset["canonical_row_count"],
            }
        else:
            subset_info = {"status": "missing", "path": args.subset}

    audits = [
        audit_file(f, corpus_ids=corpus_ids, subset_ids=subset_ids,
                   min_score=args.min_score, max_score=args.max_score)
        for f in files
    ]

    warnings = []
    for a in audits:
        if a["rows"]["malformed_row_count"]:
            warnings.append(f"{os.path.basename(a['path'])}: {a['rows']['malformed_row_count']} malformed rows")
        if a["rows"]["invalid_score_count"]:
            warnings.append(f"{os.path.basename(a['path'])}: {a['rows']['invalid_score_count']} invalid/out-of-range scores")
        if a["policy_sensitivity"]["load_bearing_conflicts"]:
            warnings.append(f"{os.path.basename(a['path'])}: load-bearing duplicate conflicts on "
                            f"{a['policy_sensitivity']['differing_id_count']} uids")
        for scope in ("corpus", "subset"):
            cov = a["coverage"][scope]
            if cov.get("status") == "mismatch":
                warnings.append(f"{os.path.basename(a['path'])}: {scope} coverage mismatch "
                                f"(missing={cov['missing_count']} extra={cov['extra_count']})")
        if not a["metadata_presence"]["corpus_version_in_rows"]:
            warnings.append(f"{os.path.basename(a['path'])}: no corpus-version metadata in rows")
    if missing:
        warnings.append("unmatched input patterns: " + ", ".join(missing))
    if corpus_info["status"] == "missing":
        warnings.append(f"corpus reference missing: {corpus_info['path']}")
    if subset_info["status"] == "missing":
        warnings.append(f"subset reference missing: {subset_info['path']}")

    summary = {
        "file_count": len(audits),
        "total_row_count": sum(a["rows"]["row_count"] for a in audits),
        "total_canonical_row_count": sum(a["rows"]["canonical_row_count"] for a in audits),
        "total_malformed_row_count": sum(a["rows"]["malformed_row_count"] for a in audits),
        "total_invalid_score_count": sum(a["rows"]["invalid_score_count"] for a in audits),
        "total_duplicate_row_count": sum(a["duplicates"]["duplicate_row_count"] for a in audits),
        "total_conflicting_duplicate_uid_count": sum(a["duplicates"]["conflicting_duplicate_uid_count"] for a in audits),
        "load_bearing_conflict_file_count": sum(1 for a in audits if a["policy_sensitivity"]["load_bearing_conflicts"]),
        "exact_corpus_coverage_file_count": sum(1 for a in audits if a["coverage"]["corpus"].get("status") == "exact"),
        "warnings": warnings,
    }

    report = {
        "audit": "score_integrity",
        "dedupe_policy": "first_occurrence",
        "score_range_check": {"min_score": args.min_score, "max_score": args.max_score},
        "corpus_reference": corpus_info,
        "subset_reference": subset_info,
        "missing_inputs": missing,
        "summary": summary,
        "files": audits,
    }
    report["report_sha256"] = sc.canonical_json_sha256({k: v for k, v in report.items() if k != "report_sha256"})

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, sort_keys=True, allow_nan=False)
        fh.write("\n")

    md = render_markdown(report)
    os.makedirs(os.path.dirname(os.path.abspath(args.out_md)), exist_ok=True)
    with open(args.out_md, "w", encoding="utf-8") as fh:
        fh.write(md)

    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
