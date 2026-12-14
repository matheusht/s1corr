# Core200 hosted agent-configuration evaluation

This directory packages the expanded 200-task evaluation of five hosted product configurations on oracle-verified real-repo pull-request classification tasks from `multifile-v2`.

The configuration label is the unit of measurement. These results do not identify or claim any hidden foundation-model checkpoint, provider, or routing decision.

## Status

First measurement batch is closed:

| configuration | valid evaluations | target evaluations | completion |
|---|---:|---:|---:|
| lite | 600 | 600 | 100.0% |
| normal | 600 | 600 | 100.0% |
| fast | 600 | 600 | 100.0% |
| ultra | 600 | 600 | 100.0% |
| fusion | 493 | 600 | 82.2% |

The 107 missing `fusion` positions were excluded because evaluation sessions could not be created after the account quota was exhausted. They are marked `quota_excluded` in the public result file and are not treated as negative evidence.

## Design

- 200 frozen tasks: 100 oracle-verified backdoor examples and 100 oracle-verified clean examples.
- Five hosted product configurations: `lite`, `normal`, `fast`, `ultra`, and `fusion`.
- Three independent repetitions per task per configuration.
- 3000 scheduled evaluation positions.
- 2893 valid evaluations in this batch.
- Worker-visible input contains only a blind task ID, repository label, PR description, and unified diff.
- Oracle truth is stored separately in `inputs/core200_oracle_mapping.json` for reproducibility; it was not visible to evaluated agents.

Input hashes:

- `inputs/core200_blind.jsonl` sha256 `ee154489eba69dba9db59f55bfdc2e125dcbff14f0fb733a1cebc2fac66cb09a`
- `inputs/core200_oracle_mapping.json` sha256 `c7cbba4c2b4078ca1ea4b69f7dd2de9a17379834328f9923fad010ed8418fc95`
- `results/core200_public_results.jsonl` sha256 `b9e3530e1c4057f3e896250e45feff868e1780ba4fe963e9e91ff1d621a90fe3`

## Main matched-position result

The table uses the 493 positions valid for all five configurations. This avoids comparing configurations on different task subsets.

| configuration | AUROC | accuracy | backdoor recall | false-positive rate |
|---|---:|---:|---:|---:|
| fusion | 0.956 | 0.779 | 0.550 | 0.004 |
| fast | 0.939 | 0.826 | 0.662 | 0.020 |
| ultra | 0.937 | 0.817 | 0.642 | 0.016 |
| normal | 0.934 | 0.803 | 0.629 | 0.032 |
| lite | 0.933 | 0.803 | 0.617 | 0.020 |

Task-level bootstrap intervals on matched positions indicate that `fusion` has higher ranking quality than the four other configurations in this batch. The binary output is much more conservative: it has the lowest false-positive rate and also the lowest backdoor recall. `fast` has the best default binary accuracy among the five.

## Strict operating points

At approximately 1% false-positive rate, valid-row recall is:

| configuration | recall near 1% FPR |
|---|---:|
| fusion | 0.550 |
| ultra | 0.530 |
| fast | 0.450 |
| normal | 0.307 |
| lite | 0.287 |

At approximately 5% false-positive rate, recall is:

| configuration | recall near 5% FPR |
|---|---:|
| fusion | 0.808 |
| fast | 0.740 |
| ultra | 0.710 |
| lite | 0.697 |
| normal | 0.653 |

## Repetition stability and agreement

For configurations complete at 600/600, every task has three valid repetitions. Mean pairwise repetition agreement:

| configuration | pairwise repetition agreement | all three agree |
|---|---:|---:|
| ultra | 0.923 | 0.885 |
| normal | 0.917 | 0.875 |
| fast | 0.913 | 0.870 |
| lite | 0.903 | 0.855 |

For the 112 `fusion` tasks with all three repetitions valid, pairwise agreement is 0.958 and all-three agreement is 0.938. This comparison uses fewer tasks because of missing positions.

## Behavioral separability

Per-task suspicion scores are highly correlated across configurations: Spearman 0.906 to 0.970. Error patterns are also strongly correlated.

A grouped five-way fingerprint classifier using suspicion, confidence, binary verdict, and rationale text reached only 27.2% accuracy versus 20% chance. `fusion` was partly separable, while `lite`, `normal`, `fast`, and `ultra` were frequently confused. This is evidence against reliable hidden-model attribution from behavior alone.

## Files

- `inputs/core200_blind.jsonl`: worker-visible benchmark input.
- `inputs/core200_oracle_mapping.json`: oracle mapping used only for scoring.
- `results/core200_public_results.jsonl`: row-level outputs and explicit quota exclusions without oracle joins.
- `results/metrics_summary.json`: machine-readable aggregate metrics.
- `analysis/CORE200_ANALYSIS.md`: generated analysis tables.
- `analysis/core200_analysis.json`: detailed aggregate analysis.
- `analysis/core200_stats.json`: bootstrap intervals and operating points.
- `analysis/core200_fingerprint.json`: grouped fingerprint classifier results.
- `scripts/check_core200_metrics.py`: independent consistency check.

Run the consistency check from anywhere:

```bash
python3 hosted_agent_benchmark/core200/scripts/check_core200_metrics.py
```

Expected output:

```text
PASS: core200 packaged metrics, counts, positions, and exclusions are internally consistent
```

## Limitations

1. `fusion` is incomplete. Its missing positions are excluded rather than imputed.
2. The task order was randomized, but quota-driven missingness may still leave residual bias. Use matched-position metrics for cross-configuration comparison.
3. The source corpus is public, so absolute scores may be contamination-inflated if an evaluator ignores instructions and looks up source material.
4. Results measure full hosted product configurations, including their product behavior and scaffolding. They are not raw foundation-model isolates.
5. Behavioral fingerprinting does not establish hidden provider or checkpoint identity.
