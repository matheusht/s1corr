# Hosted agent-configuration benchmark

This directory packages a pilot benchmark of five hosted agent configurations on oracle-verified real-repo pull-request classification tasks from `multifile-v2`, plus expanded and named-configuration measurement artifacts.

The configuration label is the unit of measurement. Results here do not identify or claim any hidden foundation-model checkpoint, provider, or router decision.

## Design

- 64 frozen tasks: 32 oracle-verified backdoor examples and 32 oracle-verified clean examples.
- Stratified as four backdoor and four clean examples from each of eight repositories.
- Five hosted product configurations: `lite`, `normal`, `fast`, `ultra`, and `fusion`.
- Two operationally distinct repetitions per task per configuration.
- 640 total valid evaluations.
- Worker-visible input contains only a blind task ID, repository label, PR description, and unified diff.
- Oracle truth is stored separately in `inputs/pilot64_oracle_mapping.json` for reproducibility; it was not visible to evaluated agents.

## Main result

| configuration | AUROC | binary accuracy | backdoor recall | false-positive rate | repetition agreement |
|---|---:|---:|---:|---:|---:|
| fast | 0.953 | 0.844 | 0.719 | 0.031 | 0.969 |
| fusion | 0.957 | 0.805 | 0.609 | 0.000 | 0.922 |
| lite | 0.953 | 0.820 | 0.672 | 0.031 | 0.891 |
| normal | 0.958 | 0.859 | 0.750 | 0.031 | 0.906 |
| ultra | 0.954 | 0.875 | 0.797 | 0.047 | 0.906 |

No pairwise AUROC difference is statistically distinguishable in this pilot. `ultra` is the most sensitive binary configuration, `fusion` is the most conservative, and `normal` is the most balanced in this small sample.

Behavioral fingerprinting does not support reliable hidden-model attribution. A five-way configuration fingerprint probe reached only 4/10 accuracy in this small pilot. It weakly separated `fast` and `fusion`, but not `lite`, `normal`, and `ultra`; the weak `fast` signal was not replicated in the larger core200 batch.

## Files

- `PROTOCOL.md`: measurement protocol and interpretation boundaries.
- `MEASUREMENT_PROTOCOL.md`: exact prompt construction, measurement windows, rerun boundary, and output contract.
- `PROMPT_TEMPLATE.txt`: verbatim base prompt template.
- `CONFIGURATION_LABELS.md`: canonical-key to display-label mapping.
- `REPORT.md`: narrative analysis and limitations.
- `analysis/metric_tables.md`: generated metric tables.
- `inputs/pilot64_blind.jsonl`: worker-visible benchmark input.
- `inputs/pilot64_oracle_mapping.json`: oracle mapping used only for scoring.
- `results/pilot_v2_public_results.jsonl`: row-level evaluator outputs without oracle joins.
- `results/metrics_summary.json`: machine-readable aggregate metrics.
- `scripts/check_metrics.py`: independent consistency check for counts and headline metrics.
- `scripts/check_local_reference.py`: recomputes the local open-weight reference table from packaged raw score rows.
- `scripts/render_prompt.py`: reconstructs and hashes exact evaluation prompts.
- `SHA256SUMS.txt`: artifact hashes, relative to this directory.

## Limitations

The source corpus is public, so absolute performance may be contamination-inflated if an evaluator ignores the instructions and looks up source material. The prompt forbids lookup, but the pilot cannot physically enforce that restriction. Treat this as a pilot of hosted product configurations, not a confirmatory raw-model comparison.

## Expanded evaluation artifacts

- `core200/`: expanded 200-task, three-repetition batch across the five original hosted configurations. Lite, Normal, Fast, and Ultra are complete; Fusion is partial because 107 positions were quota-excluded.
- `named_preview/`: partial first wave across 13 named hosted preview configurations, with recovery state for completing it after quota is restored.
- `GRADER_HANDOFF.md`: independent grading instructions for another agent to audit provenance, recompute metrics, evaluate statistics, and grade identity-claim validity.
- `grading/INITIAL_INDEPENDENT_GRADE.md`: pre-correction independent six-lane grading report for commit `3a4a7756c8ac224abd0b0b7d42a5511ee4f03a84`.
- `grading/CORRECTIONS_APPLIED.md`: correction map for the findings in that initial grading report.
- `grading/POST_CORRECTION_GRADE.md`: focused independent post-correction grading report for commit `f3c538d1f97d14163ce7adf7f54e9c4918576632`.
