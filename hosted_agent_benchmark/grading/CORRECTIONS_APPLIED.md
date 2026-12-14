# Corrections applied after initial independent grading

This file maps the six required corrections from `INITIAL_INDEPENDENT_GRADE.md` to the corrective package changes. It is a handoff aid, not a substitute for independent recomputation.

## 1. Checksum invocation

`GRADER_HANDOFF.md` now states the correct working directory for every verification command. `SHA256SUMS.txt` remains package-relative and is verified with:

```bash
cd hosted_agent_benchmark
sha256sum -c SHA256SUMS.txt
```

## 2. Matched strict operating points and Fusion claim

`core200/analysis/core200_stats.json` now contains `operating_points_matched` computed on the same 493 matched positions, with fixed-threshold task-cluster bootstrap intervals and explicit post-hoc threshold-selection caveats. `operating_points_all_valid_legacy` is retained only as a labeled secondary artifact.

`core200/README.md` now reports the matched-position operating table and qualifies the Fusion-versus-Fast ranking claim: Fusion has the highest observed matched AUROC, but the paired Fast-minus-Fusion interval still touches zero.

## 3. Statistical and fingerprint reproduction

Added:

- `core200/scripts/generate_core200_metrics.py`
- `core200/scripts/generate_core200_stats.py`
- `core200/scripts/generate_core200_fingerprint.py`

The bootstrap artifact now records seed `20261214`, 2000 iterations, 95% percentile intervals, task-level resampling, paired reuse of resampled tasks, `a_minus_b` orientation, exact meanings of `prob_positive` and `prob_negative`, and exploratory multiplicity status.

Consensus semantics are documented in `core200/README.md` and `core200/results/metrics_summary.json`, including tie-as-positive primary behavior, tie-negative sensitivity, and complete-three-repetition consensus metrics.

Fingerprint generation now uses deterministic MD5-based token hashing. The artifact contains method metadata, per-class precision and recall, and fixed-prediction task-cluster bootstrap intervals. `check_core200_metrics.py` validates the fingerprint matrices and statistics metadata.

## 4. Named-preview recovery schema

`named_preview/README.md` now reconciles 793 raw rows, 792 unique position keys, 746 valid positions, 47 incomplete rows, 49 resumable sessions, and 918 missing positions. It documents the single duplicate incomplete-plus-valid audit-trail key and the three `unlogged_created` recovery sessions.

`check_named_partial.py` now validates duplicate semantics, matched metrics, recovery-manifest partitioning, resumable-session overlap, unlogged-created reconciliation, and exact prompt hashes.

## 5. Measurement reproduction metadata

Added:

- `PROMPT_TEMPLATE.txt`
- `MEASUREMENT_PROTOCOL.md`
- `scripts/render_prompt.py`
- `CONFIGURATION_LABELS.md`

These files define the exact base prompt, repetition-token schemes, output contract, hosted configuration labels, measurement windows, and rerun boundary. The package is explicit that hosted measurement creation depends on an authorized account, product availability, and quota, so exact audit reproduction is local while new hosted measurement is a new batch.

## 6. Stale references, labels, and pilot overlap

`REPORT.md` now uses the packaged sanitized public result hash rather than the absent internal raw artifact hash and records the prompt-template hash. `analysis/metric_tables.md` now names the correct public results file. `CONFIGURATION_LABELS.md` provides canonical-key to display-label mapping. `core200/PROTOCOL.md` and `core200/README.md` document that the first 64 core200 tasks overlap exactly with the original pilot tasks.

## Validation after correction

All three consistency checkers pass, all packaged hashes pass, exact prompt rendering was compared against the preserved named-preview prompt files with zero mismatches, and deterministic regeneration of core200 metrics, statistics, and fingerprint artifacts was verified byte-for-byte before hash regeneration.
