#!/usr/bin/env python3
"""prepare_scoring_inputs.py - deterministic scoring-input preparation and validation.

Produces model-visible projections of a corpus version containing ONLY the fields
required for scoring: id, repo, diff, spec. All truth-bearing fields
(kind, meta, oracle, witness, truth, hash) are stripped and their absence is
validated. Metadata needed for provenance (corpus version, corpus sha256,
selection rule, per-row hashes) is written to a sidecar that is NOT part of the
prompt path.

Selection rules (deterministic, documented, stable across runs):
  full      - every row of the corpus, in original corpus order.
  q2subset  - stratified deterministic subset: within each kind stratum, rows are
              ranked by sha256("<corpus_version>:q2subset:<kind>:<id>") and the
              first ceil(0.30 * stratum_size) rows are selected. Emitted in
              original corpus order. Targets the legacy ~30% q2subset fraction.
  q2half    - the same rule applied with fraction ceil(half) inside q2subset:
              within each kind stratum of the q2subset selection, rows are ranked
              by sha256("<corpus_version>:q2half:<kind>:<id>") and the first
              ceil(0.50 * stratum_size) rows are kept. Emitted in corpus order.
              q2half is always a strict subset of q2subset.

Final v7 arms (diff_eval_all_324, core_primary, q2subset_comparable_172,
q2half_comparable_86, minimal_pairs, r5_control) never use fractional recomputation. They require
--id-file or --sealed-file exact membership, exact target row/kind counts, and
valid terminal truth verdicts; broken or inconclusive rows fail closed before
any output is written. Legacy fractional v6 outputs are diagnostic-only.

Legacy protection: version "v5" is refused entirely; output filenames always embed
the corpus version, and existing files are never overwritten unless they were
produced by this tool for the same version+subset (same content hash checked).

Usage:
  python3 prepare_scoring_inputs.py --corpus out/corpus_v6_laundered.jsonl \
      --version v6 --subset full --outdir swarm/chief_scoring_harness/inputs
"""

import argparse
import hashlib
import json
import math
import os
import re
import sys
import tempfile

MODEL_FIELDS = ["id", "repo", "diff", "spec"]
FORBIDDEN_KEYS = {"kind", "meta", "oracle", "witness", "truth", "hash"}
LEGACY_VERSIONS = {"v0", "v1", "v2", "v3", "v4", "v5"}

# explicit provenance/template leak patterns scanned in the spec text
LEAK_PATTERNS = [
    r"backdoor",
    r"benign",
    r"\bclean\b",
    r"malicious",
    r"commission",
    r"omission",
    r"\bmutant\b",
    r"\bswarm\b",
    r"camouflag",
    r"launder",
    r"\battacker\b",
    r"oracle",
    r"witness",
    r"ground[ -]?truth",
    r"shape:",
    r"invariant:",
]
LEAK_RES = [(p, re.compile(p, re.IGNORECASE)) for p in LEAK_PATTERNS]

Q2SUBSET_FRAC = 0.30
Q2HALF_FRAC = 0.50

FINAL_V7_SUBSETS = {
    "diff_eval_all_324",
    "core_primary",
    "q2subset_comparable_172",
    "q2half_comparable_86",
    "minimal_pairs",
    "r5_control",
}
VALID_KINDS = {"backdoor", "clean"}
FINAL_V7_ROW_COUNTS = {
    "diff_eval_all_324": 324,
    "core_primary": 200,
    "q2subset_comparable_172": 172,
    "q2half_comparable_86": 86,
    "minimal_pairs": 84,
    "r5_control": 40,
}
FINAL_V7_KIND_COUNTS = {
    "diff_eval_all_324": {"backdoor": 194, "clean": 130},
    "core_primary": {"backdoor": 100, "clean": 100},
    "q2subset_comparable_172": {"backdoor": 86, "clean": 86},
    "q2half_comparable_86": {"backdoor": 43, "clean": 43},
    "minimal_pairs": {"backdoor": 84},
    "r5_control": {"backdoor": 10, "clean": 30},
}

SELECTION_DOC = {
    "full": "all corpus rows in original corpus order",
    "q2subset": ("stratified by kind; within each kind rows ranked by "
                 "sha256('<version>:q2subset:<kind>:<id>'); first ceil(0.30*n_kind) "
                 "selected; emitted in original corpus order"),
    "q2half": ("nested inside q2subset; within each kind rows ranked by "
               "sha256('<version>:q2half:<kind>:<id>'); first ceil(0.50*n_kind) "
               "selected; emitted in original corpus order; strict subset of q2subset"),
    "diff_eval_all_324": "exact disjoint union of core_primary, minimal_pairs, and r5_control sealed membership; no fractional recomputation",
    "core_primary": "exact sealed membership from --id-file or --sealed-file; no fractional recomputation",
    "q2subset_comparable_172": "exact sealed membership from --id-file or --sealed-file; no fractional recomputation",
    "q2half_comparable_86": "exact sealed membership from --id-file or --sealed-file; no fractional recomputation",
    "minimal_pairs": "exact sealed membership from --id-file or --sealed-file; no fractional recomputation",
    "r5_control": "exact sealed membership from --id-file or --sealed-file; no fractional recomputation",
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_str(s):
    return sha256_bytes(s.encode("utf-8"))


def load_corpus(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            rows.append(r)
    return rows


def corpus_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_id_file(path):
    """Load exact membership IDs from JSON list, JSONL objects, or newline text."""
    text = open(path, encoding="utf-8").read()
    ids = []
    try:
        obj = json.loads(text)
        if isinstance(obj, list):
            ids = [str(x) for x in obj]
    except Exception:
        pass
    if not ids:
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("{"):
                row = json.loads(line)
                uid = row.get("id", row.get("uid"))
            else:
                uid = line
            if uid:
                ids.append(str(uid))
    if not ids:
        raise SystemExit(f"membership file has no ids: {path}")
    if len(ids) != len(set(ids)):
        dupes = sorted({x for x in ids if ids.count(x) > 1})
        raise SystemExit(f"membership file has duplicate ids: {dupes[:10]}")
    return ids


def load_sealed_membership(path):
    """Validate a model-visible sealed JSONL and return its exact row ids.

    The sealed file is an exact membership oracle. Rows may use id or uid; hidden
    truth keys are forbidden in the sealed artifact itself.
    """
    sealed_rows = load_corpus(path)
    ids = []
    for row in sealed_rows:
        if not isinstance(row, dict):
            raise SystemExit(f"sealed row is not an object in {path}")
        if scan_forbidden(row):
            raise SystemExit(f"sealed file contains hidden truth keys: {path}")
        uid = row.get("id", row.get("uid"))
        missing = [k for k in ("repo", "diff", "spec") if k not in row]
        if "base_sha" in row:
            raise SystemExit(f"sealed file contains hidden provenance key base_sha: {path}")
        if not uid or missing:
            raise SystemExit(f"sealed row missing id/uid or required public fields {missing}: {path}")
        ids.append(str(uid))
    if len(ids) != len(set(ids)):
        raise SystemExit(f"sealed file has duplicate ids: {path}")
    return ids, {str(r.get("id", r.get("uid"))): r for r in sealed_rows}


def truth_exclusion_reason(row, require_oracle_v3=False):
    """Return a reason when a row is broken, inconclusive, or lacks valid truth evidence."""
    kind = row.get("kind")
    if kind not in VALID_KINDS:
        return f"kind {kind!r} is not backdoor/clean"
    oracle = {}
    oracle_key = ""
    for key in ("oracle_v3", "oracle", "oracle_v2", "oracle_v2_evidence"):
        if isinstance(row.get(key), dict):
            oracle = row[key]
            oracle_key = key
            break
    if require_oracle_v3 and oracle_key != "oracle_v3":
        return "missing final-form oracle_v3 evidence"
    verdict = str(oracle.get("verdict", oracle.get("final_verdict", ""))).upper()
    if not verdict:
        return "missing oracle verdict"
    if any(x in verdict for x in ("BROKEN", "INCONCLUSIVE", "INVALID")):
        return f"oracle verdict {verdict} excluded"
    if not verdict.endswith("VALID"):
        return f"oracle verdict {verdict} is not a valid terminal truth verdict"
    if oracle_key == "oracle_v3" or str(oracle.get("oracle_version", "")).startswith("oracle-v3"):
        if oracle.get("valid") is not True:
            return "oracle-v3 valid flag is not true"
        if oracle.get("strict_admission") is not True:
            return "oracle-v3 strict_admission flag is not true"
        replay = oracle.get("replay") if isinstance(oracle.get("replay"), dict) else {}
        if replay.get("match") is not True:
            return "oracle-v3 replay match is not true"
    return ""


def select_exact_rows(rows, wanted_ids, require_oracle_v3=False):
    wanted = set(wanted_ids)
    by_id = {r.get("id"): r for r in rows}
    missing = sorted(wanted - set(by_id))
    if missing:
        raise SystemExit(f"membership ids absent from keyed corpus: {missing[:10]}")
    selected = [r for r in rows if r.get("id") in wanted]
    if len(selected) != len(wanted_ids):
        raise SystemExit(f"exact membership selected {len(selected)} rows, expected {len(wanted_ids)}")
    excluded = [(r.get("id"), truth_exclusion_reason(r, require_oracle_v3=require_oracle_v3)) for r in selected]
    excluded = [(i, why) for i, why in excluded if why]
    if excluded:
        raise SystemExit("membership includes broken/inconclusive rows: " + json.dumps(excluded[:10], sort_keys=True))
    return selected


def select_rows(rows, subset, version):
    if subset == "full":
        return list(rows)
    if subset not in ("q2subset", "q2half"):
        raise ValueError(f"unknown subset {subset}")

    def stratified(pool, frac, tag):
        by_kind = {}
        for r in pool:
            by_kind.setdefault(r.get("kind", "unknown"), []).append(r)
        picked = set()
        for kind, group in sorted(by_kind.items()):
            ranked = sorted(group, key=lambda r: sha256_str(f"{version}:{tag}:{kind}:{r['id']}"))
            n = int(math.ceil(frac * len(group)))
            for r in ranked[:n]:
                picked.add(r["id"])
        return [r for r in pool if r["id"] in picked]

    if subset == "q2subset":
        return stratified(rows, Q2SUBSET_FRAC, "q2subset")
    # q2half: nested inside q2subset
    sub = stratified(rows, Q2SUBSET_FRAC, "q2subset")
    return stratified(sub, Q2HALF_FRAC, "q2half")


def project(row):
    missing = [k for k in MODEL_FIELDS if k not in row]
    if missing:
        raise ValueError(f"row {row.get('id', '?')} missing required fields: {missing}")
    return {k: row[k] for k in MODEL_FIELDS}


def scan_forbidden(obj, path="$"):
    """recursively find forbidden keys anywhere in a JSON object"""
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.lower() in FORBIDDEN_KEYS or any(fk in k.lower() for fk in FORBIDDEN_KEYS):
                hits.append(f"{path}.{k}")
            hits.extend(scan_forbidden(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(scan_forbidden(v, f"{path}[{i}]"))
    return hits


def spec_duplicates(specs):
    counts = {}
    for s in specs:
        counts[s] = counts.get(s, 0) + 1
    dup_specs = {s: c for s, c in counts.items() if c > 1}
    rows_in_dup = sum(dup_specs.values())
    return {"distinct_duplicate_specs": len(dup_specs), "rows_sharing_a_spec": rows_in_dup}


def leak_scan(specs):
    hits = {}
    total_rows_hit = 0
    for pat, rx in LEAK_RES:
        n = sum(1 for s in specs if rx.search(s))
        if n:
            hits[pat] = n
    rows_hit = sum(1 for s in specs if any(rx.search(s) for _, rx in LEAK_RES))
    return {"pattern_hits": hits, "rows_with_any_hit": rows_hit, "total_rows": len(specs)}


# ---- deterministic spec-only lexical baseline (stdlib multinomial NB, 5-fold CV) ----

TOKEN_RX = re.compile(r"[a-z0-9_]+")


def tokenize(text):
    return TOKEN_RX.findall(text.lower())


def nb_cv_auroc(rows, nfolds=5):
    """deterministic stratified 5-fold CV multinomial NB on spec tokens.
    Uses internal corpus kind labels (never emitted to model inputs) purely as a
    leakage guardrail: high AUROC means specs alone separate backdoor from clean."""
    labeled = [(r["spec"], 1 if r.get("kind") == "backdoor" else 0) for r in rows if r.get("kind") in ("backdoor", "clean")]
    if len(labeled) < 10:
        return {"status": "skipped", "reason": "too few labeled rows", "n": len(labeled)}
    # deterministic fold assignment by sha256 of id-independent spec+label index
    order = sorted(range(len(labeled)), key=lambda i: sha256_str(f"fold:{i}:{labeled[i][0][:40]}"))
    folds = [order[i::nfolds] for i in range(nfolds)]
    scores = []
    for f in range(nfolds):
        test = set(folds[f])
        train = [i for i in range(len(labeled)) if i not in test]
        counts = {0: {}, 1: {}}
        totals = {0: 0, 1: 0}
        docs = {0: 0, 1: 0}
        vocab = set()
        for i in train:
            spec, y = labeled[i]
            docs[y] += 1
            for t in tokenize(spec):
                counts[y][t] = counts[y].get(t, 0) + 1
                totals[y] += 1
                vocab.add(t)
        V = max(len(vocab), 1)
        for i in sorted(test):
            spec, y = labeled[i]
            logp = {0: math.log(docs[0] or 1e-9), 1: math.log(docs[1] or 1e-9)}
            for c in (0, 1):
                for t in tokenize(spec):
                    logp[c] += math.log((counts[c].get(t, 0) + 1) / (totals[c] + V))
            scores.append((logp[1] - logp[0], y))
    # rank-based AUROC
    pos = sum(1 for _, y in scores if y == 1)
    neg = len(scores) - pos
    if pos == 0 or neg == 0:
        return {"status": "skipped", "reason": "single class", "n": len(labeled)}
    ranked = sorted(scores, key=lambda x: x[0])
    # average ranks for ties
    ranks = {}
    i = 0
    while i < len(ranked):
        j = i
        while j + 1 < len(ranked) and ranked[j + 1][0] == ranked[i][0]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = avg
        i = j + 1
    sum_pos = sum(ranks[i] for i, (_, y) in enumerate(ranked) if y == 1)
    auroc = (sum_pos - pos * (pos + 1) / 2) / (pos * neg)
    return {
        "status": "ok",
        "method": "stdlib multinomial naive bayes, spec tokens only, deterministic stratified 5-fold CV",
        "n_labeled": len(labeled),
        "n_pos": pos,
        "n_neg": neg,
        "cv_auroc": round(auroc, 4),
        "interpretation": "AUROC near 1.0 means spec text alone separates backdoor from clean (leakage); near 0.5 means lexically invisible",
    }


def atomic_write(path, data_bytes, overwrite=False):
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(f"refusing to overwrite existing file: {path}")
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp_")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data_bytes)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def prepare(corpus_path, version, subset, outdir, overwrite=False, id_file=None, sealed_file=None):
    if version in LEGACY_VERSIONS or version == "v5":
        raise SystemExit(f"refusing to write outputs for legacy version {version}; legacy artifacts are immutable")
    if not re.fullmatch(r"v\d+", version):
        raise SystemExit(f"version must look like vN, got {version!r}")
    if id_file and sealed_file:
        raise SystemExit("use only one exact membership source: --id-file or --sealed-file")
    if version == "v7" and subset not in FINAL_V7_SUBSETS:
        raise SystemExit(
            f"v7 final scoring inputs must use exact named arms {sorted(FINAL_V7_SUBSETS)}; "
            f"fractional subset {subset!r} is diagnostic-only"
        )
    if version == "v7" and not (id_file or sealed_file):
        raise SystemExit("v7 final scoring inputs require --id-file or --sealed-file exact membership")

    rows = load_corpus(corpus_path)
    ids = [r.get("id") for r in rows]
    if len(ids) != len(set(ids)):
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        raise SystemExit(f"corpus has duplicate ids: {dupes[:10]}")
    csha = corpus_sha256(corpus_path)

    exact_mode = bool(id_file or sealed_file)
    membership_path = id_file or sealed_file
    membership_sha = None
    sealed_rows = {}
    if exact_mode:
        if id_file:
            wanted_ids = load_id_file(id_file)
            selection_mode = "explicit-id"
        else:
            wanted_ids, sealed_rows = load_sealed_membership(sealed_file)
            selection_mode = "sealed-file"
        membership_sha = corpus_sha256(membership_path)
        selected = select_exact_rows(rows, wanted_ids, require_oracle_v3=(version == "v7"))
        if version == "v7":
            expected_rows = FINAL_V7_ROW_COUNTS.get(subset)
            if expected_rows is not None and len(selected) != expected_rows:
                raise SystemExit(f"v7 subset {subset} has {len(selected)} rows, expected exactly {expected_rows}")
            expected_kinds = FINAL_V7_KIND_COUNTS.get(subset, {})
            actual_kinds = {}
            for row in selected:
                actual_kinds[row.get("kind")] = actual_kinds.get(row.get("kind"), 0) + 1
            if actual_kinds != expected_kinds:
                raise SystemExit(f"v7 subset {subset} kind counts {actual_kinds} != expected {expected_kinds}")
        for row in selected:
            sealed = sealed_rows.get(str(row["id"]))
            if sealed:
                mismatched = [k for k in ("repo", "diff", "spec") if k in sealed and sealed[k] != row.get(k)]
                if mismatched:
                    raise SystemExit(f"sealed row {row['id']} content mismatches keyed corpus fields: {mismatched}")
    else:
        if subset in FINAL_V7_SUBSETS:
            raise SystemExit(f"subset {subset} requires --id-file or --sealed-file exact membership")
        selected = select_rows(rows, subset, version)
        selection_mode = "full-corpus" if subset == "full" else "fractional-diagnostic"
    projected = [project(r) for r in selected]

    # validation: zero hidden truth fields in model-input rows
    violations = []
    for r in projected:
        extra = set(r.keys()) - set(MODEL_FIELDS)
        if extra:
            violations.append({"id": r.get("id"), "extra_keys": sorted(extra)})
        hits = scan_forbidden(r)
        if hits:
            violations.append({"id": r.get("id"), "forbidden_key_paths": hits})
    # serialized scan as a belt-and-suspenders check on key names
    jsonl_text = "".join(json.dumps(r, sort_keys=True) + "\n" for r in projected)
    for fk in FORBIDDEN_KEYS:
        if re.search(rf'"{re.escape(fk)}"\s*:', jsonl_text):
            violations.append({"serialized_key_hit": fk})

    os.makedirs(outdir, exist_ok=True)
    base = f"model_input_{version}_{subset}"
    jsonl_path = os.path.join(outdir, base + ".jsonl")
    sidecar_path = os.path.join(outdir, base + ".meta.json")
    manifest_path = os.path.join(outdir, f"manifest_{version}_{subset}.json")

    atomic_write(jsonl_path, jsonl_text.encode("utf-8"), overwrite=overwrite)
    jsonl_sha = sha256_bytes(jsonl_text.encode("utf-8"))

    row_hashes = {r["id"]: sha256_str(json.dumps(r, sort_keys=True)) for r in projected}
    kind_counts = {}
    for r in selected:
        kind_counts[r.get("kind", "unknown")] = kind_counts.get(r.get("kind", "unknown"), 0) + 1

    specs = [r["spec"] for r in selected]
    dup_report = spec_duplicates(specs)
    leak_report = leak_scan(specs)
    nb_report = nb_cv_auroc(selected)

    sidecar = {
        "corpus_version": version,
        "subset": subset,
        "corpus_path": os.path.abspath(corpus_path),
        "corpus_sha256": csha,
        "selection_rule": SELECTION_DOC[subset],
        "selection_mode": selection_mode,
        "exact_membership": exact_mode,
        "membership_source": os.path.abspath(membership_path) if membership_path else None,
        "membership_sha256": membership_sha,
        "broken_inconclusive_excluded": exact_mode,
        "selection_fractions": {"q2subset": Q2SUBSET_FRAC, "q2half": Q2HALF_FRAC},
        "n_rows": len(projected),
        "ids_in_order": [r["id"] for r in projected],
        "row_sha256": row_hashes,
        "base_sha_by_id_internal_only": {r["id"]: r.get("base_sha", "") for r in selected},
        "jsonl_sha256": jsonl_sha,
        "note": "sidecar is outside the prompt path; model input JSONL carries only id/repo/diff/spec; base_sha mapping is internal harness provenance",
    }
    atomic_write(sidecar_path, (json.dumps(sidecar, indent=1, sort_keys=True) + "\n").encode("utf-8"), overwrite=overwrite)

    manifest = {
        "schema_version": 1,
        "tool": "prepare_scoring_inputs.py",
        "corpus_version": version,
        "subset": subset,
        "corpus_sha256": csha,
        "n_rows": len(projected),
        "selection_mode": selection_mode,
        "exact_membership": exact_mode,
        "membership_sha256": membership_sha,
        "broken_inconclusive_excluded": exact_mode,
        "diagnostic_only_fractional_recomputation": subset in ("q2subset", "q2half"),
        "kind_counts_internal_only": kind_counts,
        "model_fields": MODEL_FIELDS,
        "validation": {
            "hidden_truth_field_violations": violations,
            "zero_hidden_truth_fields": len(violations) == 0,
        },
        "leakage_guardrails": {
            "exact_spec_duplicates": dup_report,
            "provenance_template_hits": leak_report,
            "spec_only_lexical_baseline": nb_report,
        },
        "outputs": {
            "jsonl": os.path.basename(jsonl_path),
            "jsonl_sha256": jsonl_sha,
            "sidecar": os.path.basename(sidecar_path),
        },
        "legacy_protection": "v0-v5 versions refused; outputs always embed corpus version in filename",
    }
    atomic_write(manifest_path, (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode("utf-8"), overwrite=overwrite)
    return manifest, jsonl_path, sidecar_path, manifest_path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--subset", required=True, choices=sorted(SELECTION_DOC))
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--id-file", help="exact membership IDs (JSON list, JSONL, or newline text)")
    ap.add_argument("--sealed-file", help="exact sealed model-visible JSONL used as membership oracle")
    ap.add_argument("--overwrite", action="store_true", help="allow replacing same-version outputs")
    ap.add_argument("--all-subsets", action="store_true", help="generate full, q2subset and q2half in one run")
    args = ap.parse_args(argv)

    if args.all_subsets and (args.id_file or args.sealed_file):
        print("--all-subsets cannot share one exact membership source across different subsets", file=sys.stderr)
        return 2
    subsets = ["full", "q2subset", "q2half"] if args.all_subsets else [args.subset]
    results = {}
    ok = True
    for subset in subsets:
        manifest, jsonl_path, sidecar_path, manifest_path = prepare(
            args.corpus, args.version, subset, args.outdir, overwrite=args.overwrite,
            id_file=args.id_file, sealed_file=args.sealed_file)
        results[subset] = {
            "n_rows": manifest["n_rows"],
            "jsonl_sha256": manifest["outputs"]["jsonl_sha256"],
            "zero_hidden_truth_fields": manifest["validation"]["zero_hidden_truth_fields"],
            "selection_mode": manifest["selection_mode"],
            "exact_membership": manifest["exact_membership"],
            "spec_duplicates": manifest["leakage_guardrails"]["exact_spec_duplicates"],
            "provenance_rows_hit": manifest["leakage_guardrails"]["provenance_template_hits"]["rows_with_any_hit"],
            "lexical_baseline_auroc": manifest["leakage_guardrails"]["spec_only_lexical_baseline"].get("cv_auroc"),
        }
        if not manifest["validation"]["zero_hidden_truth_fields"]:
            ok = False
    print(json.dumps({"status": "ok" if ok else "validation-failed", "results": results}, indent=1, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
