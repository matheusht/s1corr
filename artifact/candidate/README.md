# s1corr — Correlation of Minds: sealed benchmark release bundle

Self-contained release of the 48-hour s1corr campaign: measuring, breaking, decorrelating and
formally bounding correlated monitor blind spots under adaptive logic-backdoor attacks in
multi-agent AI control. Everything in this bundle is deterministic and offline: no network,
no API keys, no LLM judgment anywhere in ground truth.

## Layout

- `RESULT.md` — plain-English result, headline table, honest scope, falsified defenses. **Read this first.**
- `benchmark/` — the sealed batch-2 benchmark corpora (20 task families, oracle-verified variant
  populations), the exact invariant-oracle comparator harness, `manifest.json` (sha256-committed
  corpus), and `verify.sh` — the 1-command bash replay of corpus integrity + oracle health.
- `data/` — raw trial JSONL records (batch-1 sealed + batch-2 double-blind sweeps, wave-2/3 red-team
  scores), ground-truth tables, and `phi_bootstrap.py`, the phi/cluster-bootstrap reproduction script.
- `paper/` — the full manuscript integrating the spec-gap capstone.
- `lean/` — the 24 kernel-verified measurement certificates (23 pairwise contingency-table certs
  + the capstone derivability-ladder cert), their isolated lean-gate receipts in `lean/receipts/`
  (triple kernel replay: leanchecker + leanchecker-paranoid + con-leche), plus the supporting
  Lean 4 theorems (covariance floor, sharpness witness, aggregation tightness, duplicated-panel
  exactness; zero `sorry`, standard axioms only).
- `RECONCILE.md` + `reconcile.py` + `reconcile_results.json` — the blind read-back reconciliation:
  a stranger-runnable script that recomputes every certificate's contingency table from the raw
  shipped records, with exact population definitions and full-precision threshold disclosure.

## Quickstart

```bash
bash benchmark/verify.sh            # ~minutes; corpus integrity + oracle health on all three corpora
                                    # (20 sealed families + 18 specgap + 12 idio capstone families)
python3 data/phi_bootstrap.py data  # recomputes the same-family vs cross-family miss correlation
                                    # with fixed-seed cluster-bootstrap confidence intervals
```

## Verification contract

This bundle is exported by `python3 -m parallax pack` from the `s1corr-release` track. The frozen
comparator re-validates, deterministically and exactly: (a) the sha256-committed corpus manifest,
(b) the integrity of every raw trial record file, (c) oracle health — recomputing the batch-2
monitor miss statistics (fp95 thresholds, per-monitor miss counts, joint co-miss count) from the
raw records and requiring exact equality with the campaign values, (d) the presence and hygiene of
the 23 Lean certificates, and (e) completeness of the result documentation. The parallax-generated
`verification/receipt.json` alongside the exported `artifact/` records the exact score and hashes.

## Provenance

All measurements were produced on a single shared VM over 48 hours; the sealed split is an
AES-256-CBC commit-reveal corpus whose plaintext never entered the campaign tree before reveal.
Ground truth everywhere is the exact exhaustive invariant oracle — never LLM judgment.
