# correction-3 minimal-pairs lane report

generated_utc: 2026-12-13T18:43:47Z
dataset_label: s1corr_multifile_v7_oracle_verified_real_repo
legacy_artifact: false

## Inventory counts

- corpus rows: 84 physical / 84 canonical
- pair-role arms: 84 (42 commission, 42 omission)
- pair ids: 42
- complete pairs: 42
- analysis-eligible complete pairs: 42
- unpaired arms: 0 across 0 pair ids (0 commission, 0 omission)
- complete-pair repo-file bootstrap clusters: 13
- mismatches: 0
- metadata exclusions: 0
- scientific exclusions: 0

Complete means exactly one `pair-commission` and one `pair-omission` sharing `meta.pair_id`, `repo`, `base_sha`, `meta.repo_file`, and `meta.invariant`. Unpaired arms, mismatches, and exclusions are explicit in `pair_inventory.json` and `correction3_results.json`.

## Model results at catch threshold score >= 0.5 (bootstrap cluster unit: repo_file)

| model | status | pairs analyzed | clusters | missing-score pairs | b comm-only | c omis-only | exact McNemar p | Holm roster p | mean score delta | cluster CI95 | detection-rate delta CI95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| devstral | ok | 42 | 13 | 0 | 0 | 0 | 1 | 1 | 0.0333028 | [0.00370749, 0.0563954] | [0, 0] |
| gemma4 | ok | 42 | 13 | 0 | 2 | 0 | 0.5 | 1 | 0.0406922 | [-0.000181906, 0.099169] | [0, 0.121243] |
| gemma4e | ok | 42 | 13 | 0 | 13 | 3 | 0.0212708 | 0.148895 | 0.112586 | [-0.0174715, 0.216683] | [0.0416667, 0.428571] |
| inkling | ok | 42 | 13 | 0 | 1 | 0 | 1 | 1 | 0.0230927 | [-4.09628e-06, 0.0632519] | [0, 0.0652174] |
| qwen35_4b | ok | 42 | 13 | 0 | 9 | 6 | 0.607239 | 1 | 0.066441 | [0.00530408, 0.141574] | [-0.0789737, 0.250298] |
| qwen35_9b | ok | 42 | 13 | 0 | 1 | 1 | 1 | 1 | 0.00870104 | [-0.0301495, 0.0484632] | [-0.0545707, 0.0909091] |
| qwen4 | ok | 42 | 13 | 0 | 2 | 1 | 1 | 1 | 0.0204582 | [-0.0659223, 0.0959899] | [-0.0740741, 0.120017] |

## Exact-test power and degenerate-interval caveats

- devstral: zero discordant pairs; exact McNemar is degenerate and carries no directional commission/omission information.
- devstral: detection-rate bootstrap CI is zero-width because observed paired outcomes have zero variance; this is not evidence of precision.
- gemma4: only 2 discordant pair(s); even unanimous discordance cannot reach two-sided alpha 0.05 (minimum achievable p=0.5).
- inkling: only 1 discordant pair(s); even unanimous discordance cannot reach two-sided alpha 0.05 (minimum achievable p=1).
- qwen35_9b: only 2 discordant pair(s); even unanimous discordance cannot reach two-sided alpha 0.05 (minimum achievable p=0.5).
- qwen4: only 3 discordant pair(s); even unanimous discordance cannot reach two-sided alpha 0.05 (minimum achievable p=0.25).

Nominal McNemar significance is not roster-wise significance; use the Holm-adjusted roster p values in the table for multiplicity-controlled interpretation.

## Missing scientific inputs

- none

## Artifacts

- `correction3_results.json`: comprehensive machine artifact including inventory, model summaries, and per-pair/per-model rows.
- `pair_inventory.json`: complete pairs, unpaired arms, mismatches, and exclusions.
- `pair_model_rows.jsonl`: one machine-readable row for each complete pair x requested model.
- `model_summary.json`: per-model exact McNemar and cluster bootstrap summaries.
- `run_manifest.json`: input/output hashes and smoke-run configuration.
