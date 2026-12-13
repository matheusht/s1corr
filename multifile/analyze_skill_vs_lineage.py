#!/usr/bin/env python3
"""Skill-vs-lineage regression and permutation battery.

Inputs are CLI/config supplied.  Scores use first-uid canonicalization from
score_common; pair overlap statistics reuse correction-2 finite-cohort rules.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import random
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import score_common as sc
import analyze_correction2 as c2

DEFAULT_Q = "0.40"
DEFAULT_MAX_EXACT_PERMUTATIONS = 10000
DEFAULT_MONTE_CARLO_PERMUTATIONS = 2000


def _transpose(x: Sequence[Sequence[float]]) -> List[List[float]]:
    return [list(row) for row in zip(*x)]


def _matmul(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> List[List[float]]:
    return [[sum(row[k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for row in a]


def _matvec(a: Sequence[Sequence[float]], x: Sequence[float]) -> List[float]:
    return [sum(row[j] * x[j] for j in range(len(x))) for row in a]


def matrix_rank(a: Sequence[Sequence[float]], tol: float = 1e-10) -> int:
    m = [list(row) for row in a]
    if not m:
        return 0
    rows, cols = len(m), len(m[0])
    rank = 0
    col = 0
    while rank < rows and col < cols:
        pivot = max(range(rank, rows), key=lambda r: abs(m[r][col]))
        if abs(m[pivot][col]) <= tol:
            col += 1
            continue
        m[rank], m[pivot] = m[pivot], m[rank]
        pv = m[rank][col]
        for r in range(rows):
            if r == rank:
                continue
            factor = m[r][col] / pv
            if factor:
                for j in range(col, cols):
                    m[r][j] -= factor * m[rank][j]
        rank += 1
        col += 1
    return rank


def invert_matrix(a: Sequence[Sequence[float]], tol: float = 1e-12) -> Optional[List[List[float]]]:
    n = len(a)
    if n == 0 or any(len(row) != n for row in a):
        raise ValueError("matrix must be square")
    aug = [list(map(float, a[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot][col]) <= tol:
            return None
        aug[col], aug[pivot] = aug[pivot], aug[col]
        pv = aug[col][col]
        aug[col] = [x / pv for x in aug[col]]
        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            if factor:
                aug[r] = [x - factor * y for x, y in zip(aug[r], aug[col])]
    return [row[n:] for row in aug]


def fit_ols(rows: Sequence[Mapping[str, Any]], same_family_values: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    y = [float(r["phi"]) for r in rows]
    dauc = [float(r["dauc"]) for r in rows]
    sf = list(same_family_values) if same_family_values is not None else [int(r["same_family"]) for r in rows]
    x = [[1.0, d, float(s)] for d, s in zip(dauc, sf)]
    xt = _transpose(x)
    xtx = _matmul(xt, x)
    xtxinv = invert_matrix(xtx)
    rank = matrix_rank(x)
    if xtxinv is None or rank < 3:
        return {
            "status": "singular_design_matrix",
            "rank": rank,
            "n": len(rows),
            "coefficients": None,
            "same_family_coefficient": None,
        }
    xty = [sum(x[i][j] * y[i] for i in range(len(y))) for j in range(3)]
    beta = _matvec(xtxinv, xty)
    fitted = _matvec(x, beta)
    resid = [yy - ff for yy, ff in zip(y, fitted)]
    sse = sum(e * e for e in resid)
    ybar = sum(y) / len(y)
    sst = sum((yy - ybar) ** 2 for yy in y)
    df = len(y) - rank
    covariance = None
    standard_errors = None
    if df > 0:
        sigma2 = sse / df
        covariance = [[sigma2 * v for v in row] for row in xtxinv]
        standard_errors = [math.sqrt(max(0.0, covariance[i][i])) for i in range(3)]
    return {
        "status": "fit",
        "rank": rank,
        "n": len(rows),
        "residual_df": df,
        "coefficients": {"intercept": beta[0], "abs_delta_auroc": beta[1], "same_family": beta[2]},
        "same_family_coefficient": beta[2],
        "fitted": fitted,
        "residuals": resid,
        "sse": sse,
        "r2": (1.0 - sse / sst) if sst > 0 else None,
        "standard_errors": standard_errors,
        "covariance": covariance,
    }


def distinct_permutation_tuples(labels: Sequence[str]) -> List[Tuple[str, ...]]:
    counts = Counter(labels)
    out: List[Tuple[str, ...]] = []
    current: List[str] = []

    def rec() -> None:
        if len(current) == len(labels):
            out.append(tuple(current))
            return
        for label in sorted(counts):
            if counts[label] == 0:
                continue
            counts[label] -= 1
            current.append(label)
            rec()
            current.pop()
            counts[label] += 1

    rec()
    return out


def distinct_permutation_count(labels: Sequence[str]) -> int:
    n = math.factorial(len(labels))
    for count in Counter(labels).values():
        n //= math.factorial(count)
    return n


def permuted_family_assignments(models: Sequence[str], labels: Sequence[str], seed: int, monte_carlo: int, max_exact: int) -> Tuple[List[Tuple[str, ...]], str, int]:
    exact_count = distinct_permutation_count(labels)
    if exact_count <= max_exact:
        return distinct_permutation_tuples(labels), "exact_enumeration", exact_count
    rng = random.Random(seed)
    seen = set()
    draws = []
    # Sampling with replacement is intentional for very large permutation spaces;
    # unique assignment count is reported separately from draw count.
    for _ in range(monte_carlo):
        vals = list(labels)
        rng.shuffle(vals)
        tup = tuple(vals)
        seen.add(tup)
        draws.append(tup)
    return draws, "deterministic_monte_carlo", len(seen)


def auroc_for_model(experiment: Mapping[str, Any], model: str) -> Dict[str, Any]:
    scores = c2.loaded_scores(experiment, model)
    if scores is None:
        return {"status": "missing_score_file", "auroc": None, "positive_n": 0, "negative_n": 0}
    pos = [uid for uid in experiment["positive_ids"] if uid in scores]
    neg = [uid for uid in experiment["negative_ids"] if uid in scores]
    labels = [True] * len(pos) + [False] * len(neg)
    vals = [scores[uid] for uid in pos] + [scores[uid] for uid in neg]
    try:
        value = sc.auroc(labels, vals, positive_label=True) if labels else None
    except ValueError:
        value = None
    status = "ok" if value is not None else "insufficient_or_degenerate_classes"
    return {"status": status, "auroc": value, "positive_n": len(pos), "negative_n": len(neg)}


def build_pair_row(experiment: Mapping[str, Any], a: str, b: str, quantile_text: str) -> Dict[str, Any]:
    options = experiment["options"]
    min_n = int(options["min_paired_n"])
    families = options.get("families", {})
    cohorts = c2.pair_cohorts(experiment, a, b)
    row: Dict[str, Any] = {
        "pair": [a, b],
        "family_a": families.get(a),
        "family_b": families.get(b),
        "same_family": None,
        "cohorts": {k: v for k, v in cohorts.items() if k not in {"positive_ids", "negative_ids"}},
        "phi": None,
        "phi_over_max": None,
        "dauc": None,
        "status": "missing_input",
        "regression_eligible": False,
    }
    if cohorts["status"] == "missing_score_file":
        row["status"] = "missing_score_file"
        row["missing_models"] = cohorts.get("missing_models", [])
        return row
    if cohorts["status"] != "ok":
        row["status"] = cohorts["status"]
        return row
    if len(cohorts["positive_ids"]) < min_n:
        row["status"] = "insufficient_positive_overlap"
        row["reason"] = f"paired positive n={len(cohorts['positive_ids'])} below configured minimum {min_n}"
        return row

    sa = c2.loaded_scores(experiment, a)
    sb = c2.loaded_scores(experiment, b)
    assert sa is not None and sb is not None
    pos = cohorts["positive_ids"]
    q = c2.parse_decimal_fraction(quantile_text)
    points_a = c2.achievable_miss_points(sa, pos)
    points_b = c2.achievable_miss_points(sb, pos)
    sel = c2.select_common_achievable(points_a, points_b, q)
    row["operating_point"] = sel
    if "achieved" not in sel:
        row["status"] = sel["status"]
        return row
    ea = {uid for uid in pos if sa[uid] < float(sel["threshold_a"])}
    eb = {uid for uid in pos if sb[uid] < float(sel["threshold_b"])}
    assoc = c2.association_from_events(pos, ea, eb, min_n, experiment=experiment, label=quantile_text)
    row["association"] = assoc
    row["phi"] = assoc.get("phi")
    row["phi_over_max"] = assoc.get("phi_over_max")
    if row["phi"] is None:
        row["status"] = "degenerate_association"
        return row

    aa = experiment["auroc"][a]
    ab = experiment["auroc"][b]
    row["auroc_a"] = aa.get("auroc")
    row["auroc_b"] = ab.get("auroc")
    if aa.get("auroc") is None or ab.get("auroc") is None:
        row["status"] = "missing_or_degenerate_auroc"
        return row
    row["dauc"] = abs(float(aa["auroc"]) - float(ab["auroc"]))
    if families.get(a) is None or families.get(b) is None:
        row["status"] = "unknown_family"
        return row
    row["same_family"] = int(families[a] == families[b])
    row["status"] = "complete"
    row["regression_eligible"] = True
    return row


def inventory(models: Sequence[str], experiment: Mapping[str, Any], rows: Sequence[Mapping[str, Any]]) -> Dict[str, Any]:
    loads = experiment["score_loads"]
    status_counts: Dict[str, int] = {}
    for row in rows:
        status_counts[row["status"]] = status_counts.get(row["status"], 0) + 1
    complete = [r for r in rows if r["status"] == "complete"]
    families = experiment["options"].get("families", {})
    family_counts = Counter(families.get(m) for m in models if families.get(m) is not None)
    loaded_family_counts = Counter(families.get(m) for m in models if loads.get(m, {}).get("status") == "loaded" and families.get(m) is not None)
    return {
        "models_declared": list(models),
        "models_declared_count": len(models),
        "models_loaded": [m for m in models if loads.get(m, {}).get("status") == "loaded"],
        "models_missing": [m for m in models if loads.get(m, {}).get("status") == "missing_score_file"],
        "models_load_error": [m for m in models if loads.get(m, {}).get("status") == "load_error"],
        "possible_pair_cells": len(rows),
        "complete_pair_cells": len(complete),
        "missing_or_excluded_pair_cells": len(rows) - len(complete),
        "pair_status_counts": status_counts,
        "same_family_cells_present": sum(1 for r in complete if r.get("same_family") == 1),
        "cross_family_cells_present": sum(1 for r in complete if r.get("same_family") == 0),
        "unknown_family_cells": sum(1 for r in rows if r.get("status") == "unknown_family"),
        "declared_family_counts": dict(family_counts),
        "loaded_family_counts": dict(loaded_family_counts),
        "first_uid_conflicting_duplicate_uids": {
            m: loads[m].get("conflicting_duplicate_uid_count") for m in models if loads.get(m, {}).get("status") == "loaded"
        },
    }


def low_power_warnings(rows: Sequence[Mapping[str, Any]], fit: Mapping[str, Any], perm: Mapping[str, Any], family_counts: Mapping[str, int]) -> List[str]:
    complete = [r for r in rows if r["status"] == "complete"]
    warnings = []
    n = len(complete)
    if n < 10:
        warnings.append(f"low power: only {n} complete pair cells")
    sf = sum(1 for r in complete if r.get("same_family") == 1)
    cf = sum(1 for r in complete if r.get("same_family") == 0)
    if sf < 2:
        warnings.append(f"low power/separation risk: only {sf} same-family pair cell(s)")
    if cf < 2:
        warnings.append(f"low power/separation risk: only {cf} cross-family pair cell(s)")
    if len({round(float(r["dauc"]), 12) for r in complete}) < 3:
        warnings.append("low power: fewer than 3 distinct |delta AUROC| values")
    if fit.get("status") == "fit" and fit.get("residual_df", 0) < 3:
        warnings.append(f"low power: regression residual degrees of freedom {fit.get('residual_df')}")
    if fit.get("status") != "fit":
        warnings.append(f"regression unavailable: {fit.get('status')}")
    if perm.get("status") != "performed":
        warnings.append(f"permutation test unavailable: {perm.get('status')}")
    elif perm.get("unique_assignment_count", 0) < 20:
        warnings.append(f"permutation support is very small: {perm.get('unique_assignment_count')} unique assignments")
    singleton = sum(1 for count in family_counts.values() if count == 1)
    if singleton:
        warnings.append(f"lineage design is sparse: {singleton} family/families have only one loaded model")
    return warnings


def regression_and_permutation(experiment: Mapping[str, Any], rows: Sequence[Mapping[str, Any]], seed: int, mc_reps: int, max_exact: int) -> Dict[str, Any]:
    options = experiment["options"]
    complete = [dict(r) for r in rows if r["status"] == "complete"]
    fit = fit_ols(complete) if complete else {"status": "no_complete_pair_cells", "n": 0, "coefficients": None, "same_family_coefficient": None}
    result: Dict[str, Any] = {"regression": fit, "permutation": {"status": "not_attempted"}}

    models = sorted({m for r in complete for m in r["pair"]})
    fams = options.get("families", {})
    labels = [fams[m] for m in models]
    obs = fit.get("same_family_coefficient") if fit.get("status") == "fit" else None
    if obs is None:
        result["permutation"] = {"status": "regression_unavailable", "p_two_sided": None}
    elif len(set(labels)) == len(labels):
        result["permutation"] = {"status": "no_repeated_family_labels", "p_two_sided": None}
    else:
        assignments, method, unique_count = permuted_family_assignments(models, labels, seed, mc_reps, max_exact)
        stats = []
        skipped = 0
        tol = 1e-12
        for assignment in assignments:
            fam_map = dict(zip(models, assignment))
            perm_rows = []
            sfvals = []
            for r in complete:
                if r["pair"][0] not in fam_map or r["pair"][1] not in fam_map:
                    continue
                perm_rows.append(r)
                sfvals.append(int(fam_map[r["pair"][0]] == fam_map[r["pair"][1]]))
            pfit = fit_ols(perm_rows, sfvals)
            val = pfit.get("same_family_coefficient") if pfit.get("status") == "fit" else None
            if val is None:
                skipped += 1
            else:
                stats.append(float(val))
        if stats:
            ge_abs = sum(1 for x in stats if abs(x) >= abs(float(obs)) - tol)
            ge_pos = sum(1 for x in stats if x >= float(obs) - tol)
            le_neg = sum(1 for x in stats if x <= float(obs) + tol)
            result["permutation"] = {
                "status": "performed",
                "method": method,
                "permutation_units": "model family labels; pair outcomes and |delta AUROC| fixed",
                "draw_count": len(assignments),
                "unique_assignment_count": unique_count,
                "valid_fit_count": len(stats),
                "singular_fit_count": skipped,
                "observed_same_family_coefficient": obs,
                "p_two_sided": ge_abs / len(stats),
                "p_greater": ge_pos / len(stats),
                "p_less": le_neg / len(stats),
                "seed": seed,
                "exact_count_includes_observed_assignment": method == "exact_enumeration",
                "coefficient_min": min(stats),
                "coefficient_max": max(stats),
            }
        else:
            result["permutation"] = {"status": "all_permutation_fits_singular", "p_two_sided": None, "draw_count": len(assignments)}

    same = [r["phi"] for r in complete if r.get("same_family") == 1]
    cross = [r["phi"] for r in complete if r.get("same_family") == 0]
    result["descriptive"] = {
        "same_family_n": len(same),
        "cross_family_n": len(cross),
        "same_family_mean_phi": (sum(same) / len(same)) if same else None,
        "cross_family_mean_phi": (sum(cross) / len(cross)) if cross else None,
        "mean_difference_same_minus_cross": ((sum(same) / len(same)) - (sum(cross) / len(cross))) if same and cross else None,
    }
    return result


def markdown_summary(result: Mapping[str, Any]) -> str:
    inv = result["inventory"]
    reg = result["skill_lineage_test"]["regression"]
    perm = result["skill_lineage_test"]["permutation"]
    lines = [
        "# skill-vs-lineage fragment",
        "",
        f"Validity label: `{result['performance_validity']['label']}`; legacy-invalid flag: `{str(result['performance_validity']['legacy_invalid']).lower()}`.",
        f"Complete pair cells: {inv['complete_pair_cells']}/{inv['possible_pair_cells']}; missing/excluded: {inv['missing_or_excluded_pair_cells']}.",
        f"Same-family cells: {inv['same_family_cells_present']}; cross-family cells: {inv['cross_family_cells_present']}; unknown-family cells: {inv['unknown_family_cells']}.",
        "",
        "| pair | phi | phi/max | abs_dAUROC | same family | cells a,b,c,d | status |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    fmt = lambda x: "NA" if x is None else f"{float(x):.3f}"
    for row in result["rows"]:
        cells = (row.get("association") or {}).get("cells")
        cell_text = "-" if not cells else f"{cells['a']},{cells['b']},{cells['c']},{cells['d']}"
        lines.append(
            f"| {'x'.join(row['pair'])} | {fmt(row.get('phi'))} | {fmt(row.get('phi_over_max'))} | {fmt(row.get('dauc'))} | {row.get('same_family')} | {cell_text} | {row['status']} |"
        )
    coef = (reg.get("coefficients") or {}).get("same_family") if isinstance(reg.get("coefficients"), dict) else None
    lines += [
        "",
        f"Regression status: `{reg.get('status')}`; same-family coefficient: `{fmt(coef)}`; permutation status: `{perm.get('status')}`, two-sided p: `{fmt(perm.get('p_two_sided'))}`.",
        "Warnings: " + ("; ".join(result["low_power_warnings"]) if result["low_power_warnings"] else "none"),
    ]
    quantile_results = result.get("quantile_results")
    if isinstance(quantile_results, dict) and quantile_results:
        lines += [
            "",
            "## matched-miss-rate quantile sensitivity",
            "",
            f"Primary quantile: `{result.get('primary_quantile_target') or result.get('quantile_target')}`. Sensitivity rows are secondary operating points, not independent confirmatory tests.",
            "",
            "| quantile | same-family coefficient | permutation status | two-sided p | regression status | warnings |",
            "|---:|---:|---|---:|---|---|",
        ]
        for q in sorted(quantile_results, key=lambda x: float(x)):
            sub = quantile_results[q]
            sub_reg = sub.get("skill_lineage_test", {}).get("regression", {})
            sub_perm = sub.get("skill_lineage_test", {}).get("permutation", {})
            sub_coef = (sub_reg.get("coefficients") or {}).get("same_family") if isinstance(sub_reg.get("coefficients"), dict) else None
            sub_warnings = sub.get("low_power_warnings") or []
            lines.append(
                f"| {q} | {fmt(sub_coef)} | {sub_perm.get('status')} | {fmt(sub_perm.get('p_two_sided'))} | {sub_reg.get('status')} | {len(sub_warnings)} |"
            )
    return "\n".join(lines) + "\n"


def build_skill_battery(options: Mapping[str, Any], quantile_text: str = DEFAULT_Q, seed: int = 0, mc_reps: int = DEFAULT_MONTE_CARLO_PERMUTATIONS, max_exact: int = DEFAULT_MAX_EXACT_PERMUTATIONS) -> Dict[str, Any]:
    quantile_parts = [x.strip() for x in str(quantile_text).split(",") if x.strip()]
    if len(quantile_parts) > 1:
        by_quantile = {
            q: build_skill_battery(options, q, seed=seed, mc_reps=mc_reps, max_exact=max_exact)
            for q in quantile_parts
        }
        primary_q = "0.40" if "0.40" in by_quantile else ("0.4" if "0.4" in by_quantile else quantile_parts[0])
        combined = copy.deepcopy(by_quantile[primary_q])
        combined["quantile_target"] = ",".join(quantile_parts)
        combined["primary_quantile_target"] = primary_q
        combined["quantile_results"] = by_quantile
        combined["measurement_definitions"]["multi_quantile_battery"] = "quantile_results contains one complete regression/permutation battery for each requested matched miss-rate quantile; top-level rows/test are the primary 40% battery when present"
        return combined
    experiment = c2.load_experiment(options)
    models = list(options["scores"])
    experiment["auroc"] = {m: auroc_for_model(experiment, m) for m in models}
    rows = [build_pair_row(experiment, a, b, quantile_text) for a, b in combinations(models, 2)]
    test = regression_and_permutation(experiment, rows, seed=seed, mc_reps=mc_reps, max_exact=max_exact)
    inv = inventory(models, experiment, rows)
    family_counts = inv["loaded_family_counts"]
    warnings = low_power_warnings(rows, test["regression"], test["permutation"], family_counts)
    score_integrity = {
        name: {k: v for k, v in row.items() if k not in {"scores", "ids"}}
        for name, row in experiment["score_loads"].items()
    }
    return {
        "artifact_type": "skill_vs_lineage_battery",
        "schema_version": 1,
        "performance_validity": {
            "label": options["validity_label"],
            "legacy_invalid": bool(options["legacy_invalid"]),
            "note": "when legacy_invalid is true, performance numbers are smoke-test mechanics only and must not be used as scientific evidence",
        },
        "measurement_definitions": {
            "response_phi": "phi for paired positive-item miss events at the emitted matched achieved miss-rate point",
            "skill_distance": "absolute difference of per-model backdoor-vs-clean AUROC",
            "lineage": "same_family indicator supplied by config/CLI family mapping",
            "regression_model": "phi = intercept + beta_skill*|delta AUROC| + beta_lineage*same_family + error, OLS",
            "permutation": "family labels permuted across loaded models with pair outcomes fixed; exact enumeration when distinct assignments fit the configured cap",
            "dedupe_policy": "first valid uid occurrence",
        },
        "options": {k: v for k, v in options.items() if k != "scores"},
        "score_inputs": options["scores"],
        "corpus": c2.corpus_summary(experiment),
        "score_integrity": score_integrity,
        "auroc_by_model": experiment["auroc"],
        "quantile_target": quantile_text,
        "inventory": inv,
        "rows": rows,
        "skill_lineage_test": test,
        "low_power_warnings": warnings,
    }


def write_outputs(result: Mapping[str, Any], output_dir: str) -> Dict[str, str]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / "skill_vs_lineage.json"
    md_path = out / "skill_vs_lineage.md"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, sort_keys=True, allow_nan=False)
        f.write("\n")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown_summary(result))
    return {"json": str(json_path), "markdown": str(md_path)}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    c2.add_input_arguments(parser)
    parser.add_argument("--family", action="append", default=[], help="model family mapping NAME=FAMILY; repeatable")
    parser.add_argument("--quantile", default=None, help="target matched miss-rate quantile, default 0.40")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--monte-carlo-permutations", type=int, default=DEFAULT_MONTE_CARLO_PERMUTATIONS)
    parser.add_argument("--max-exact-permutations", type=int, default=DEFAULT_MAX_EXACT_PERMUTATIONS)
    args = parser.parse_args(argv)
    try:
        options = c2.input_options(args)
        cfg, _ = c2._load_json_config(args.config)
        quantile = args.quantile or str(cfg.get("quantile", DEFAULT_Q))
        result = build_skill_battery(
            options,
            quantile_text=quantile,
            seed=int(args.seed),
            mc_reps=int(args.monte_carlo_permutations),
            max_exact=int(args.max_exact_permutations),
        )
        paths = write_outputs(result, options["output_dir"])
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "complete",
        "json": paths["json"],
        "markdown": paths["markdown"],
        "inventory": result["inventory"],
        "regression_status": result["skill_lineage_test"]["regression"].get("status"),
        "permutation_status": result["skill_lineage_test"]["permutation"].get("status"),
        "validity": result["performance_validity"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
