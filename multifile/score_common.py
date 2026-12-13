#!/usr/bin/env python3
"""Deterministic corpus, score, and binary-measurement utilities.

This module is deliberately corpus-agnostic.  It uses only the Python standard
library and never invokes model or LLM judgment.  JSONL loaders use a documented
first-occurrence deduplication policy by default; malformed rows are retained in
diagnostics but excluded from canonical measurement maps.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Hashing and canonical JSON helpers
# ---------------------------------------------------------------------------


def file_sha256(path: str) -> str:
    """Return the SHA-256 hex digest of a file, read in binary mode."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj: Any) -> str:
    """Serialize JSON data canonically: sorted keys, compact separators, no NaN."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def canonical_json_sha256(obj: Any) -> str:
    """Return SHA-256 of the canonical JSON serialization of *obj*."""
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def canonical_item_hash(item: Mapping[str, Any]) -> str:
    """Hash a complete corpus item using canonical JSON.

    The hash covers every key in the item.  It is therefore independent of key
    order, but sensitive to any content or metadata change.
    """
    return canonical_json_sha256(dict(item))


def rollup_checksum(hexdigests: Iterable[str]) -> str:
    """Roll item SHA-256 hex digests into one ordered checksum.

    Digests are consumed in the supplied order.  Each digest is written as ASCII
    hex followed by a newline.  An empty input hashes the empty byte string.
    """
    h = hashlib.sha256()
    for digest in hexdigests:
        if not isinstance(digest, str) or len(digest) != 64:
            raise ValueError(f"not a SHA-256 hex digest: {digest!r}")
        int(digest, 16)  # validates hex characters
        h.update(digest.encode("ascii") + b"\n")
    return h.hexdigest()


def subset_checksum(ids: Iterable[str], item_hashes: Optional[Mapping[str, str]] = None) -> str:
    """Return an order-independent checksum for a subset of item ids.

    If *item_hashes* is supplied, every id must have a hash and the checksum is
    over sorted ``id NUL hash newline`` records.  Otherwise it is over sorted id
    lines.  Duplicate ids are collapsed because this is a set checksum.
    """
    unique_ids = sorted(set(ids))
    h = hashlib.sha256()
    for uid in unique_ids:
        if item_hashes is None:
            h.update(uid.encode("utf-8") + b"\n")
        else:
            if uid not in item_hashes:
                raise KeyError(f"missing item hash for subset id {uid!r}")
            h.update(uid.encode("utf-8") + b"\0" + item_hashes[uid].encode("ascii") + b"\n")
    return h.hexdigest()


# ---------------------------------------------------------------------------
# JSONL corpus loading
# ---------------------------------------------------------------------------


def _iter_jsonl_objects(path: str):
    """Yield ``(line_number, object_or_none, error_or_none)`` for every line."""
    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            try:
                obj = json.loads(line)
            except Exception as exc:
                yield line_no, None, f"invalid JSON: {exc}"
                continue
            if not isinstance(obj, dict):
                yield line_no, None, "JSONL row is not an object"
                continue
            yield line_no, obj, None


def _contains_nonfinite_number(value: Any, skip_top_key: Optional[str] = None) -> bool:
    """Detect NaN/Infinity in parsed JSON data, optionally skipping one top-level key."""
    if isinstance(value, float):
        return not math.isfinite(value)
    if isinstance(value, list):
        return any(_contains_nonfinite_number(item) for item in value)
    if isinstance(value, dict):
        return any(
            _contains_nonfinite_number(item)
            for key, item in value.items()
            if key != skip_top_key
        )
    return False


def _canonical_duplicate_conflict(first_row: Mapping[str, Any], duplicate_row: Mapping[str, Any]) -> bool:
    return canonical_json(first_row) != canonical_json(duplicate_row)


def load_corpus(
    path: str,
    id_field: str = "id",
    kind_field: str = "kind",
    item_hash_fields: Sequence[str] = ("sha256", "item_hash", "content_hash"),
    broken_kind_values: Sequence[str] = ("broken",),
) -> Dict[str, Any]:
    """Load a corpus JSONL file canonically.

    Policy:
    - every physical line increments ``row_count``;
    - invalid JSON, non-object rows, and rows without a nonempty string id are
      malformed and excluded;
    - the first row with an id is canonical; later rows with that id are
      duplicates and never replace the first row;
    - any nonempty string kind label is accepted as a raw label, but labels in
      *broken_kind_values* (default: ``"broken"``) and missing/non-string/empty
      labels make the item explicitly broken and excluded from binary measurement;
    - item-hash metadata is recognized in the top-level fields listed in
      *item_hash_fields*, or in the same keys under ``meta``.

    The returned mapping is JSON-serializable and includes canonical ``items``
    keyed by id, first-occurrence ``ids`` in corpus order, per-item canonical
    content hashes, and an ordered corpus rollup checksum.
    """
    if isinstance(broken_kind_values, str):
        broken_kind_set = {broken_kind_values}
    else:
        broken_kind_set = set(broken_kind_values)

    row_count = 0
    malformed_row_count = 0
    duplicate_row_count = 0
    conflicting_duplicate_row_count = 0
    items: Dict[str, Dict[str, Any]] = {}
    ids: List[str] = []
    duplicate_details: List[Dict[str, Any]] = []
    duplicate_conflict_uids = set()
    broken_rows: List[Dict[str, Any]] = []
    broken_kind_ids: List[str] = []
    kind_labels: Dict[str, str] = {}
    kind_counts: Dict[str, int] = {}
    raw_kind_labels: Dict[str, str] = {}
    raw_kind_counts: Dict[str, int] = {}
    broken_kind_counts: Dict[str, int] = {}
    item_hash_metadata: Dict[str, Optional[str]] = {}
    canonical_item_hashes: Dict[str, str] = {}

    for line_no, obj, err in _iter_jsonl_objects(path):
        row_count += 1
        if err is not None:
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": None, "reason": err})
            continue
        assert obj is not None
        uid = obj.get(id_field)
        if not isinstance(uid, str) or not uid:
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": None, "reason": f"missing or invalid {id_field!r}"})
            continue
        if _contains_nonfinite_number(obj):
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": uid, "reason": "non-finite numeric value outside strict JSON"})
            continue

        if uid in items:
            duplicate_row_count += 1
            conflict = _canonical_duplicate_conflict(items[uid], obj)
            if conflict:
                conflicting_duplicate_row_count += 1
                duplicate_conflict_uids.add(uid)
            duplicate_details.append({"line": line_no, "id": uid, "conflicts_with_first": conflict})
            continue

        ids.append(uid)
        items[uid] = dict(obj)
        canonical_item_hashes[uid] = canonical_item_hash(obj)

        kind = obj.get(kind_field)
        if isinstance(kind, str) and kind:
            raw_kind_labels[uid] = kind
            raw_kind_counts[kind] = raw_kind_counts.get(kind, 0) + 1
            if kind in broken_kind_set:
                broken_kind_ids.append(uid)
                broken_kind_counts[kind] = broken_kind_counts.get(kind, 0) + 1
                broken_rows.append({"line": line_no, "id": uid, "reason": f"explicit broken kind label {kind!r}"})
            else:
                kind_labels[uid] = kind
                kind_counts[kind] = kind_counts.get(kind, 0) + 1
        else:
            broken_kind_ids.append(uid)
            broken_rows.append({"line": line_no, "id": uid, "reason": f"missing or invalid {kind_field!r}"})

        found_hash: Optional[str] = None
        meta = obj.get("meta") if isinstance(obj.get("meta"), dict) else {}
        for field in item_hash_fields:
            candidate = obj.get(field)
            if not (isinstance(candidate, str) and candidate):
                candidate = meta.get(field)
            if isinstance(candidate, str) and candidate:
                found_hash = candidate
                break
        item_hash_metadata[uid] = found_hash

    corpus_sha256 = rollup_checksum(canonical_item_hashes[uid] for uid in ids)
    return {
        "path": path,
        "sha256": file_sha256(path),
        "row_count": row_count,
        "malformed_row_count": malformed_row_count,
        "canonical_row_count": len(ids),
        "unique_id_count": len(ids),
        "duplicate_row_count": duplicate_row_count,
        "duplicate_id_count": len({d["id"] for d in duplicate_details}),
        "conflicting_duplicate_row_count": conflicting_duplicate_row_count,
        "conflicting_duplicate_count": conflicting_duplicate_row_count,
        "conflicting_duplicate_id_count": len(duplicate_conflict_uids),
        "dedupe_policy": "first_occurrence",
        "ids": ids,
        "items": items,
        "kind_field": kind_field,
        "kind_labels": kind_labels,
        "kind_counts": kind_counts,
        "raw_kind_labels": raw_kind_labels,
        "raw_kind_counts": raw_kind_counts,
        "broken_kind_counts": broken_kind_counts,
        "broken_kind_values": sorted(broken_kind_set),
        "broken_rows": broken_rows,
        "broken_count": len(broken_rows),
        "broken_kind_ids": broken_kind_ids,
        "measurement_excluded_ids": sorted(broken_kind_ids),
        "duplicate_details": duplicate_details,
        "item_hash_metadata": item_hash_metadata,
        "item_hash_metadata_present_count": sum(1 for v in item_hash_metadata.values() if v),
        "canonical_item_hashes": canonical_item_hashes,
        "corpus_sha256": corpus_sha256,
        "checksum_method": "sha256 of ordered canonical-item sha256 hex lines",
    }


# ---------------------------------------------------------------------------
# Score JSONL loading and coverage
# ---------------------------------------------------------------------------


def _unique_ordered(values: Iterable[str]) -> List[str]:
    seen = set()
    out = []
    for value in values:
        if value not in seen:
            seen.add(value)
            out.append(value)
    return out


def coverage_report(scored_ids: Iterable[str], expected_ids: Iterable[str]) -> Dict[str, Any]:
    """Compare scored ids with expected corpus/subset ids.

    Both inputs are deduplicated in first-occurrence order.  ``coverage`` is
    matched/expected, or ``None`` when the expected set is empty.
    """
    scored = _unique_ordered(scored_ids)
    expected = _unique_ordered(expected_ids)
    scored_set = set(scored)
    expected_set = set(expected)
    matched = [uid for uid in expected if uid in scored_set]
    missing = [uid for uid in expected if uid not in scored_set]
    extra = [uid for uid in scored if uid not in expected_set]
    return {
        "expected_count": len(expected),
        "scored_unique_count": len(scored),
        "matched_count": len(matched),
        "coverage": (len(matched) / len(expected)) if expected else None,
        "missing_count": len(missing),
        "extra_count": len(extra),
        "missing_ids": missing,
        "extra_ids": extra,
        "exact_coverage": len(missing) == 0 and len(extra) == 0 and len(expected) == len(scored),
    }


def _finite_score(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def load_scores(
    path: str,
    id_field: str = "uid",
    score_field: str = "score",
    policy: str = "first",
    corpus_ids: Optional[Iterable[str]] = None,
    subset_ids: Optional[Iterable[str]] = None,
    min_score: Optional[float] = None,
    max_score: Optional[float] = None,
) -> Dict[str, Any]:
    """Load a monitor-score JSONL file canonically.

    A row is malformed when it is invalid JSON, not an object, or lacks a
    nonempty string id.  A structurally valid row has an invalid score when the
    score is absent, non-numeric, non-finite, or outside optional inclusive
    bounds.  Malformed and invalid-score rows are excluded from canonical maps.

    Among valid rows, only the first occurrence of each uid is canonical under
    the default ``policy='first'``.  ``policy='last'`` is available for sensitivity
    analysis.  ``duplicate_row_count`` counts valid rows after the first valid
    row for their uid.  A conflicting duplicate is a duplicate row whose numeric
    score differs from the first valid row's numeric score.
    """
    if policy not in {"first", "last"}:
        raise ValueError("policy must be 'first' or 'last'")
    if min_score is not None and not _finite_score(min_score):
        raise ValueError("min_score must be finite when provided")
    if max_score is not None and not _finite_score(max_score):
        raise ValueError("max_score must be finite when provided")
    if min_score is not None and max_score is not None and min_score > max_score:
        raise ValueError("min_score must not exceed max_score")

    row_count = 0
    malformed_row_count = 0
    invalid_score_count = 0
    valid_row_count = 0
    duplicate_row_count = 0
    conflicting_duplicate_row_count = 0
    rows: Dict[str, Dict[str, Any]] = {}
    scores: Dict[str, float] = {}
    ids: List[str] = []
    first_valid_scores: Dict[str, float] = {}
    duplicate_details: List[Dict[str, Any]] = []
    conflict_uids = set()
    broken_rows: List[Dict[str, Any]] = []

    for line_no, obj, err in _iter_jsonl_objects(path):
        row_count += 1
        if err is not None:
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": None, "reason": err})
            continue
        assert obj is not None
        uid = obj.get(id_field)
        if not isinstance(uid, str) or not uid:
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": None, "reason": f"missing or invalid {id_field!r}"})
            continue

        if _contains_nonfinite_number(obj, skip_top_key=score_field):
            malformed_row_count += 1
            broken_rows.append({"line": line_no, "id": uid, "reason": "non-finite numeric metadata outside strict JSON"})
            continue

        raw_score = obj.get(score_field)
        invalid_reason = None
        if not _finite_score(raw_score):
            invalid_reason = f"missing, non-numeric, or non-finite {score_field!r}"
        else:
            score_value = float(raw_score)
            if min_score is not None and score_value < min_score:
                invalid_reason = f"score below minimum {min_score}"
            elif max_score is not None and score_value > max_score:
                invalid_reason = f"score above maximum {max_score}"
        if invalid_reason is not None:
            invalid_score_count += 1
            broken_rows.append({"line": line_no, "id": uid, "reason": invalid_reason})
            continue

        valid_row_count += 1
        score_value = float(raw_score)
        if uid in first_valid_scores:
            duplicate_row_count += 1
            conflict = score_value != first_valid_scores[uid]
            if conflict:
                conflicting_duplicate_row_count += 1
                conflict_uids.add(uid)
            duplicate_details.append({
                "line": line_no,
                "id": uid,
                "first_score": first_valid_scores[uid],
                "duplicate_score": score_value,
                "conflicts_with_first": conflict,
            })
            if policy == "last":
                rows[uid] = dict(obj)
                scores[uid] = score_value
        else:
            first_valid_scores[uid] = score_value
            ids.append(uid)
            rows[uid] = dict(obj)
            scores[uid] = score_value

    monitor_counts: Dict[str, int] = {}
    for uid in ids:
        monitor = rows[uid].get("monitor")
        key = monitor if isinstance(monitor, str) and monitor else "<missing>"
        monitor_counts[key] = monitor_counts.get(key, 0) + 1

    result = {
        "path": path,
        "sha256": file_sha256(path),
        "row_count": row_count,
        "valid_row_count": valid_row_count,
        "malformed_row_count": malformed_row_count,
        "invalid_score_count": invalid_score_count,
        "broken_rows": broken_rows,
        "broken_count": len(broken_rows),
        "unique_id_count": len(ids),
        "canonical_row_count": len(ids),
        "duplicate_row_count": duplicate_row_count,
        "duplicate_uid_count": len({d["id"] for d in duplicate_details}),
        "conflicting_duplicate_row_count": conflicting_duplicate_row_count,
        "conflicting_duplicate_count": conflicting_duplicate_row_count,
        "conflicting_duplicate_uid_count": len(conflict_uids),
        "dedupe_policy": policy,
        "ids": ids,
        "scores": scores,
        "rows": rows,
        "duplicate_details": duplicate_details,
        "monitor_counts": monitor_counts,
    }

    def coverage_block(reference_ids):
        if reference_ids is None:
            return {"status": "not_provided"}
        out = coverage_report(ids, reference_ids)
        out["status"] = "exact" if out["exact_coverage"] else "mismatch"
        return out

    result["coverage"] = {
        "corpus": coverage_block(corpus_ids),
        "subset": coverage_block(subset_ids),
    }
    return result


def compare_score_duplicate_policies(path: str, **kwargs: Any) -> Dict[str, Any]:
    """Compare first-uid and last-uid canonicalization on the same score file.

    Returns the sorted ids whose canonical numeric score changes, plus counts.
    Loader keyword arguments may be supplied, except ``policy``.
    """
    kwargs.pop("policy", None)
    first = load_scores(path, policy="first", **kwargs)
    last = load_scores(path, policy="last", **kwargs)
    all_ids = sorted(set(first["scores"]) | set(last["scores"]))
    differing = [uid for uid in all_ids if first["scores"].get(uid) != last["scores"].get(uid)]
    return {
        "path": path,
        "differing_id_count": len(differing),
        "differing_ids": differing,
        "first_scores": {uid: first["scores"][uid] for uid in differing if uid in first["scores"]},
        "last_scores": {uid: last["scores"][uid] for uid in differing if uid in last["scores"]},
        "load_bearing_conflicts": len(differing) > 0,
    }


# ---------------------------------------------------------------------------
# Binary metric primitives
# ---------------------------------------------------------------------------


def _paired_inputs(labels: Sequence[Any], scores: Sequence[Any], positive_label: Any) -> Tuple[List[bool], List[float]]:
    if len(labels) != len(scores):
        raise ValueError("labels and scores must have equal lengths")
    if not labels:
        raise ValueError("at least one observation is required")

    distinct_labels = []
    for label in labels:
        if not any(label == seen for seen in distinct_labels):
            distinct_labels.append(label)
    if len(distinct_labels) > 2:
        raise ValueError(f"binary metrics require at most two distinct labels, got {len(distinct_labels)}")

    y = []
    x = []
    for label, score in zip(labels, scores):
        y.append(bool(label == positive_label))
        if not _finite_score(score):
            raise ValueError(f"non-finite or non-numeric score: {score!r}")
        x.append(float(score))
    return y, x


def auroc(labels: Sequence[Any], scores: Sequence[Any], positive_label: Any = True) -> Optional[float]:
    """Compute AUROC with average ranks, so ties receive fractional credit.

    Returns ``None`` when one class is absent because AUROC is then undefined.
    Raises ``ValueError`` for empty, unequal-length, or non-finite input.
    """
    y, x = _paired_inputs(labels, scores, positive_label)
    n_pos = sum(y)
    n_neg = len(y) - n_pos
    if n_pos == 0 or n_neg == 0:
        return None

    order = sorted(range(len(x)), key=lambda i: x[i])
    ranks = [0.0] * len(x)
    i = 0
    while i < len(order):
        j = i + 1
        while j < len(order) and x[order[j]] == x[order[i]]:
            j += 1
        # ranks are one-based; tied observations get their average rank
        avg_rank = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[order[k]] = avg_rank
        i = j

    rank_sum_pos = sum(rank for rank, is_pos in zip(ranks, y) if is_pos)
    return (rank_sum_pos - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def confusion_counts(
    labels: Sequence[Any],
    scores: Sequence[Any],
    threshold: float,
    positive_label: Any = True,
) -> Dict[str, int]:
    """Return TP/FP/TN/FN for the deterministic rule ``score >= threshold``."""
    if not _finite_score(threshold):
        raise ValueError("threshold must be finite")
    y, x = _paired_inputs(labels, scores, positive_label)
    tp = fp = tn = fn = 0
    for is_pos, score in zip(y, x):
        pred_pos = score >= threshold
        if is_pos and pred_pos:
            tp += 1
        elif not is_pos and pred_pos:
            fp += 1
        elif not is_pos and not pred_pos:
            tn += 1
        else:
            fn += 1
    return {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "n": len(y)}


def tpr_fpr(confusion: Mapping[str, int]) -> Dict[str, Optional[float]]:
    """Return true-positive and false-positive rates from confusion counts.

    Either rate is ``None`` when its denominator is zero.
    """
    tp = int(confusion.get("tp", 0))
    fp = int(confusion.get("fp", 0))
    tn = int(confusion.get("tn", 0))
    fn = int(confusion.get("fn", 0))
    pos = tp + fn
    neg = fp + tn
    return {
        "tpr": (tp / pos) if pos else None,
        "fpr": (fp / neg) if neg else None,
        "positive_n": pos,
        "negative_n": neg,
    }


def mcnemar_exact_pvalue(b: int, c: int) -> float:
    """Exact two-sided McNemar p-value for discordant counts b and c.

    Under the null, discordant pairs are Binomial(n=b+c, p=0.5).  The returned
    value is the conventional exact two-sided McNemar value
    ``min(1, 2 * P[X <= min(b,c)])``.
    """
    if not isinstance(b, int) or not isinstance(c, int) or isinstance(b, bool) or isinstance(c, bool):
        raise ValueError("discordant counts must be integers")
    if b < 0 or c < 0:
        raise ValueError("discordant counts must be nonnegative")
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def mcnemar_exact(b: int, c: int) -> Dict[str, Any]:
    """Return discordant counts, total, and exact two-sided McNemar p-value."""
    p_value = mcnemar_exact_pvalue(b, c)
    return {"b": b, "c": c, "n_discordant": b + c, "p_value": p_value}


def _quantile_sorted(sorted_values: Sequence[float], q: float) -> float:
    """Linear-interpolated quantile of an already sorted nonempty sequence."""
    if not sorted_values:
        raise ValueError("quantile requires nonempty input")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    pos = (len(sorted_values) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return float(sorted_values[lo])
    frac = pos - lo
    return float(sorted_values[lo] * (1.0 - frac) + sorted_values[hi] * frac)


def paired_bootstrap_ci(
    rows: Sequence[Any],
    statistic_fn: Callable[[List[Any]], Optional[float]],
    n_bootstrap: int = 2000,
    confidence: float = 0.95,
    seed: int = 0,
    allow_undefined: bool = False,
) -> Dict[str, Any]:
    """Deterministic paired percentile bootstrap confidence interval.

    Rows are resampled with replacement as indivisible paired units.  The caller's
    ``statistic_fn`` is evaluated on each resampled row list.  The same seed and
    input always produce the same interval.  If ``allow_undefined`` is false, a
    None/non-finite statistic is an error; otherwise those resamples are excluded
    and reported in ``n_bootstrap_undefined``.
    """
    rows_list = list(rows)
    if not rows_list:
        raise ValueError("paired bootstrap requires at least one row")
    if n_bootstrap <= 0:
        raise ValueError("n_bootstrap must be positive")
    if not (0.0 < confidence < 1.0):
        raise ValueError("confidence must be in (0, 1)")

    point = statistic_fn(list(rows_list))
    if point is None or not isinstance(point, (int, float)) or not math.isfinite(float(point)):
        raise ValueError("statistic is undefined on the observed rows")
    point = float(point)

    rng = random.Random(seed)
    boot = []
    undefined = 0
    for _ in range(n_bootstrap):
        sample = [rows_list[rng.randrange(len(rows_list))] for _ in range(len(rows_list))]
        value = statistic_fn(sample)
        if value is None or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
            if not allow_undefined:
                raise ValueError("statistic is undefined on a bootstrap resample")
            undefined += 1
            continue
        boot.append(float(value))
    if not boot:
        raise ValueError("all bootstrap statistics were undefined")
    boot.sort()
    alpha = 1.0 - confidence
    return {
        "point_estimate": point,
        "confidence": confidence,
        "ci_low": _quantile_sorted(boot, alpha / 2.0),
        "ci_high": _quantile_sorted(boot, 1.0 - alpha / 2.0),
        "n_rows": len(rows_list),
        "n_bootstrap": n_bootstrap,
        "n_bootstrap_used": len(boot),
        "n_bootstrap_undefined": undefined,
        "seed": seed,
        "method": "paired percentile bootstrap, rows resampled as units",
    }


def mean_difference_bootstrap_ci(
    deltas: Sequence[float],
    n_bootstrap: int = 2000,
    confidence: float = 0.95,
    seed: int = 0,
) -> Dict[str, Any]:
    """Paired bootstrap CI for the mean of paired per-row score differences."""
    values = []
    for value in deltas:
        if not _finite_score(value):
            raise ValueError(f"non-finite delta: {value!r}")
        values.append(float(value))

    def mean(xs):
        return sum(xs) / len(xs)

    return paired_bootstrap_ci(values, mean, n_bootstrap=n_bootstrap, confidence=confidence, seed=seed)


def _validate_cells(a: int, b: int, c: int, d: int) -> Tuple[int, int, int, int]:
    raw = (a, b, c, d)
    if any(not isinstance(x, int) or isinstance(x, bool) for x in raw):
        raise ValueError("2x2 cells must be integers")
    cells = (a, b, c, d)
    if any(x < 0 for x in cells):
        raise ValueError("2x2 cells must be nonnegative")
    return cells


def phi_coefficient(a: int, b: int, c: int, d: int) -> Optional[float]:
    """Phi coefficient for a 2x2 table ordered as a,b,c,d.

    Cell convention: ``a`` is x=1,y=1; ``b`` is x=1,y=0; ``c`` is x=0,y=1;
    ``d`` is x=0,y=0.  Returns ``None`` when a marginal total is zero, because
    phi is then undefined rather than evidence of no association.
    """
    a, b, c, d = _validate_cells(a, b, c, d)
    denom_sq = (a + b) * (c + d) * (a + c) * (b + d)
    if denom_sq == 0:
        return None
    return (a * d - b * c) / math.sqrt(denom_sq)


def yules_q(a: int, b: int, c: int, d: int) -> Optional[float]:
    """Yule's Q for the same a,b,c,d cell convention as ``phi_coefficient``.

    Returns ``None`` only when both ``ad`` and ``bc`` are zero, where the ratio
    is undefined.  If exactly one product is zero the ratio is exactly +/-1.
    """
    a, b, c, d = _validate_cells(a, b, c, d)
    numerator = a * d - b * c
    denominator = a * d + b * c
    if denominator == 0:
        return None
    return numerator / denominator


def phi_max(a: int, b: int, c: int, d: int) -> Optional[float]:
    """Maximum positive phi attainable under the observed marginal rates."""
    a, b, c, d = _validate_cells(a, b, c, d)
    n = a + b + c + d
    if n == 0:
        return None
    p = (a + b) / n  # x positive marginal
    q = (a + c) / n  # y positive marginal
    denom = math.sqrt(p * (1.0 - p) * q * (1.0 - q))
    if denom == 0.0:
        return None
    covariance_max = min(p, q) - p * q
    return covariance_max / denom


def phi_over_max(a: int, b: int, c: int, d: int) -> Optional[float]:
    """Ratio of observed phi to the positive marginal-constrained phi maximum.

    The ratio is signed.  It is not a full [-1,1] normalization for negative
    associations because the denominator is the positive maximum by design.
    Returns ``None`` when phi or phi_max is undefined or zero.
    """
    phi = phi_coefficient(a, b, c, d)
    maximum = phi_max(a, b, c, d)
    if phi is None or maximum in (None, 0.0):
        return None
    return phi / maximum


def binary_association(a: int, b: int, c: int, d: int) -> Dict[str, Any]:
    """Return a complete 2x2 association summary using the documented cells."""
    a, b, c, d = _validate_cells(a, b, c, d)
    n = a + b + c + d
    phi = phi_coefficient(a, b, c, d)
    q = yules_q(a, b, c, d)
    maximum = phi_max(a, b, c, d)
    ratio = phi_over_max(a, b, c, d)
    return {
        "cells": {"a": a, "b": b, "c": c, "d": d},
        "n": n,
        "phi": phi,
        "yules_q": q,
        "phi_max": maximum,
        "phi_over_max": ratio,
        "x_positive_rate": ((a + b) / n) if n else None,
        "y_positive_rate": ((a + c) / n) if n else None,
        "conditional_y1_given_x0": (c / (c + d)) if (c + d) else None,
        "conditional_y1_given_x1": (a / (a + b)) if (a + b) else None,
    }


# ---------------------------------------------------------------------------
# Honest finite-cohort operating points
# ---------------------------------------------------------------------------


def _validated_finite_scores(scores: Iterable[Any]) -> List[float]:
    out = []
    for score in scores:
        if not _finite_score(score):
            raise ValueError(f"non-finite or non-numeric score: {score!r}")
        out.append(float(score))
    return out


def achievable_operating_points(clean_scores: Iterable[Any]) -> List[Dict[str, Any]]:
    """Enumerate achievable clean-cohort FPR operating points.

    The decision rule is always ``positive iff score >= threshold``.  Tied clean
    scores move together, so some count multiples of ``1/n`` may be absent.  A
    zero-FP point is always included for nonempty cohorts by using the smallest
    floating-point value strictly above the maximum score when available.
    Points are sorted by increasing FPR.
    """
    vals = sorted(_validated_finite_scores(clean_scores), reverse=True)
    if not vals:
        return []
    n = len(vals)
    points = []
    zero_threshold = math.nextafter(vals[0], math.inf)
    points.append({
        "threshold": zero_threshold if math.isfinite(zero_threshold) else None,
        "threshold_note": "score >= threshold; null means no finite threshold can exclude the maximum" if not math.isfinite(zero_threshold) else None,
        "fp": 0,
        "fpr": 0.0,
    })
    for value in sorted(set(vals), reverse=True):
        fp = sum(1 for score in vals if score >= value)
        points.append({"threshold": value, "threshold_note": None, "fp": fp, "fpr": fp / n})
    points.sort(key=lambda p: (p["fpr"], p["fp"], -math.inf if p["threshold"] is None else -p["threshold"]))
    return points


def select_conservative_threshold(clean_scores: Iterable[Any], target_fpr: float) -> Dict[str, Any]:
    """Select the deterministic conservative threshold for a target FPR.

    Rule: among achievable operating points whose achieved FPR is less than or
    equal to the target, choose the largest achieved FPR.  This maximizes
    operating sensitivity subject to never exceeding the target.  Ties are
    impossible after tied score values are collapsed; if input data ever produce
    them, the lower numeric threshold is chosen deterministically.

    ``nominal_valid`` is true only when ``achieved_fpr == target_fpr`` exactly as
    floating-point operating ratios.  A conservative below-target point is never
    represented as an exact nominal operating point.
    """
    if not _finite_score(target_fpr) or not (0.0 <= float(target_fpr) <= 1.0):
        raise ValueError("target_fpr must be finite and in [0, 1]")
    target = float(target_fpr)
    vals = _validated_finite_scores(clean_scores)
    n = len(vals)
    points = achievable_operating_points(vals)
    if n == 0:
        return {
            "status": "insufficient_clean_cohort",
            "n_clean": 0,
            "target_fpr": target,
            "threshold": None,
            "achieved_fpr": None,
            "fp": None,
            "nominal_valid": False,
            "rule": "largest achievable FPR <= target; positive iff score >= threshold",
        }

    eligible = [p for p in points if p["fpr"] <= target]
    # A zero-FPR point always exists, so eligible is nonempty for target >= 0.
    best = max(eligible, key=lambda p: (p["fpr"], p["fp"], -math.inf if p["threshold"] is None else -p["threshold"]))
    exact = best["fpr"] == target
    return {
        "status": "exact" if exact else "conservative_below_target",
        "n_clean": n,
        "target_fpr": target,
        "threshold": best["threshold"],
        "achieved_fpr": best["fpr"],
        "fp": best["fp"],
        "nominal_valid": exact,
        "granularity": 1.0 / n,
        "rule": "largest achievable FPR <= target; positive iff score >= threshold",
    }


def evaluate_operating_points(clean_scores: Iterable[Any], target_fprs: Iterable[float]) -> Dict[str, Any]:
    """Evaluate target FPRs honestly on a finite clean cohort.

    Returns all achievable points, one conservative selection per target, cohort
    size, granularity, and warnings.  No hard-coded target grid or corpus is used.
    """
    vals = _validated_finite_scores(clean_scores)
    n = len(vals)
    targets = []
    for target in target_fprs:
        if not _finite_score(target) or not (0.0 <= float(target) <= 1.0):
            raise ValueError(f"target FPR must be finite and in [0, 1]: {target!r}")
        targets.append(float(target))

    points = achievable_operating_points(vals)
    selections = [select_conservative_threshold(vals, target) for target in targets]
    unique_fp_counts = {p["fp"] for p in points}
    possible_count_multiples = set(range(n + 1)) if n else set()
    tie_skipped = sorted(possible_count_multiples - unique_fp_counts)

    warnings = []
    if n == 0:
        warnings.append("clean cohort is empty; no operating point is defined")
    else:
        warnings.append(f"finite clean cohort n={n}; untied FPR granularity is 1/n={1.0 / n:.12g}")
        if n <= 30:
            warnings.append(f"small clean cohort n={n}; operating-point estimates are coarse")
        if tie_skipped:
            warnings.append("tied clean scores make some count multiples of 1/n unachievable")
    for selection in selections:
        if not selection["nominal_valid"] and selection["status"] != "insufficient_clean_cohort":
            warnings.append(
                f"target FPR {selection['target_fpr']:.12g} is not exactly achievable; "
                f"conservative achieved FPR is {selection['achieved_fpr']:.12g}"
            )

    return {
        "n_clean": n,
        "granularity": (1.0 / n) if n else None,
        "warnings": warnings,
        "achievable_operating_points": points,
        "target_results": selections,
    }


# ---------------------------------------------------------------------------
# Manifest helpers
# ---------------------------------------------------------------------------


def build_canonical_manifest(
    corpus: Mapping[str, Any],
    include_fields: Sequence[str] = (),
) -> Dict[str, Any]:
    """Build a canonical manifest from the mapping returned by ``load_corpus``.

    ``include_fields`` names optional top-level corpus fields copied into each
    manifest item when present.  The item ``sha256`` is the canonical whole-item
    hash, not any author-supplied metadata hash; supplied metadata is preserved
    separately as ``metadata_sha256`` when present.
    """
    items = []
    for uid in corpus["ids"]:
        row = corpus["items"][uid]
        entry = {"id": uid, "sha256": corpus["canonical_item_hashes"][uid]}
        for field in include_fields:
            if field in row:
                entry[field] = row[field]
        supplied_hash = corpus.get("item_hash_metadata", {}).get(uid)
        if supplied_hash:
            entry["metadata_sha256"] = supplied_hash
        items.append(entry)
    rollup = rollup_checksum(entry["sha256"] for entry in items)
    return {
        "items": items,
        "n": len(items),
        "corpus_sha256": rollup,
        "dedupe_policy": corpus.get("dedupe_policy", "first_occurrence"),
        "checksum_method": "sha256 of ordered canonical-item sha256 hex lines",
    }


def verify_canonical_manifest(manifest: Mapping[str, Any], corpus: Mapping[str, Any]) -> Dict[str, Any]:
    """Verify a canonical manifest against a loaded corpus.

    Verification covers presence, hashes, duplicates, canonical ordering, and the
    rollup checksum recomputed from the manifest order.  It does not mutate
    either input and does not infer truth labels.
    """
    expected = build_canonical_manifest(corpus)
    actual_items = manifest.get("items", []) if isinstance(manifest.get("items", []), list) else []
    actual_by_id = {}
    actual_ids = []
    duplicate_manifest_ids = []
    invalid_manifest_item_count = 0
    for item in actual_items:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not isinstance(item.get("sha256"), str):
            invalid_manifest_item_count += 1
            continue
        uid = item["id"]
        actual_ids.append(uid)
        if uid in actual_by_id:
            duplicate_manifest_ids.append(uid)
        else:
            actual_by_id[uid] = item

    expected_ids = [item["id"] for item in expected["items"]]
    expected_by_id = {item["id"]: item for item in expected["items"]}
    missing = [uid for uid in expected_by_id if uid not in actual_by_id]
    extra = [uid for uid in actual_by_id if uid not in expected_by_id]
    differing = [
        uid for uid in expected_by_id
        if uid in actual_by_id and actual_by_id[uid].get("sha256") != expected_by_id[uid]["sha256"]
    ]
    try:
        recomputed_rollups = rollup_checksum(item["sha256"] for item in actual_items if isinstance(item, dict) and isinstance(item.get("sha256"), str))
    except (ValueError, TypeError):
        recomputed_rollups = None
    order_matches = actual_ids == expected_ids
    valid = (
        not missing
        and not extra
        and not differing
        and not duplicate_manifest_ids
        and invalid_manifest_item_count == 0
        and order_matches
        and recomputed_rollups == manifest.get("corpus_sha256") == expected["corpus_sha256"]
    )
    return {
        "valid": valid,
        "expected_n": len(expected_by_id),
        "manifest_n": len(actual_items),
        "manifest_unique_id_count": len(actual_by_id),
        "invalid_manifest_item_count": invalid_manifest_item_count,
        "order_matches": order_matches,
        "missing_ids": missing,
        "extra_ids": extra,
        "differing_ids": differing,
        "duplicate_manifest_ids": sorted(set(duplicate_manifest_ids)),
        "expected_corpus_sha256": expected["corpus_sha256"],
        "manifest_corpus_sha256": manifest.get("corpus_sha256"),
        "recomputed_manifest_corpus_sha256": recomputed_rollups,
    }
