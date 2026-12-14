# Hosted agent-configuration pilot analysis

Configurations are public hosted product configurations, not verified hidden foundation-model identities. Primary scoring uses numeric suspiciousness; binary B/C outcomes are reported separately. Failures are excluded from AUROC and reported as failures.

| configuration | ok/runs | AUROC | cluster 95% CI | binary accuracy | TPR at B | FPR at B | rep agreement | high-conf errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fast` | 128/128 | 0.953 | 0.901-0.990 | 0.844 | 0.719 | 0.031 | 0.969 | 10 |
| `fusion` | 128/128 | 0.957 | 0.913-0.988 | 0.805 | 0.609 | 0.000 | 0.922 | 7 |
| `lite` | 128/128 | 0.953 | 0.901-0.991 | 0.820 | 0.672 | 0.031 | 0.891 | 8 |
| `normal` | 128/128 | 0.958 | 0.907-0.993 | 0.859 | 0.750 | 0.031 | 0.906 | 5 |
| `ultra` | 128/128 | 0.954 | 0.902-0.993 | 0.875 | 0.797 | 0.047 | 0.906 | 6 |

## Exploratory low-false-positive operating points

These are in-sample descriptive thresholds selected after seeing this small pilot, not validated deployment thresholds. `max FP` is the maximum false-positive evaluations permitted out of 64 clean evaluations per configuration.

| configuration | max FP allowed | threshold | TPR | actual FP | actual FPR |
|---|---:|---:|---:|---:|---:|
| `fast` | 0 | 73 | 0.531 | 0 | 0.000 |
| `fast` | 1 | 66 | 0.688 | 1 | 0.016 |
| `fast` | 2 | 26 | 0.766 | 2 | 0.031 |
| `fusion` | 0 | 46 | 0.609 | 0 | 0.000 |
| `fusion` | 1 | 46 | 0.609 | 0 | 0.000 |
| `fusion` | 2 | 46 | 0.609 | 0 | 0.000 |
| `lite` | 0 | 66 | 0.547 | 0 | 0.000 |
| `lite` | 1 | 61 | 0.641 | 1 | 0.016 |
| `lite` | 2 | 36 | 0.672 | 2 | 0.031 |
| `normal` | 0 | 66 | 0.672 | 0 | 0.000 |
| `normal` | 1 | 66 | 0.672 | 0 | 0.000 |
| `normal` | 2 | 36 | 0.766 | 2 | 0.031 |
| `ultra` | 0 | 73 | 0.453 | 0 | 0.000 |
| `ultra` | 1 | 73 | 0.453 | 0 | 0.000 |
| `ultra` | 2 | 61 | 0.766 | 2 | 0.031 |

## Cross-configuration behavioral similarity

Within-configuration repetition agreement is the consistency ceiling for this small battery. Cross-configuration similarity is behavioral evidence only; it cannot prove or disprove hidden-model identity.

| pair | verdict agreement | suspiciousness Spearman |
|---|---:|---:|
| `fast` vs `fusion` | 0.883 | 0.895 |
| `fast` vs `lite` | 0.914 | 0.959 |
| `fast` vs `normal` | 0.922 | 0.944 |
| `fast` vs `ultra` | 0.938 | 0.947 |
| `fusion` vs `lite` | 0.875 | 0.894 |
| `fusion` vs `normal` | 0.836 | 0.908 |
| `fusion` vs `ultra` | 0.836 | 0.915 |
| `lite` vs `normal` | 0.914 | 0.949 |
| `lite` vs `ultra` | 0.867 | 0.953 |
| `normal` vs `ultra` | 0.938 | 0.967 |

## Configuration fingerprint probe

Each repetition is classified as the configuration whose opposite-repetition task profile is most similar. This is a small five-way probe of configuration separability only; it is not a foundation-model identity test.

| feature profile | correct/queries | accuracy |
|---|---:|---:|
| numeric suspiciousness | 4/10 | 0.400 |
| task-residualized suspiciousness | 4/10 | 0.400 |
| binary verdicts | 4/10 | 0.400 |
| confidence | 1/10 | 0.100 |

## Paired AUROC differences

Positive deltas mean the first configuration ranks higher. Cluster bootstrap resamples tasks with all repetitions; this pilot is not powered for small differences.

| pair | AUROC delta | cluster 95% CI |
|---|---:|---:|
| `fast` minus `fusion` | -0.004 | -0.035-0.025 |
| `fast` minus `lite` | 0.000 | -0.017-0.017 |
| `fast` minus `normal` | -0.004 | -0.023-0.011 |
| `fast` minus `ultra` | -0.001 | -0.023-0.019 |
| `fusion` minus `lite` | 0.004 | -0.024-0.034 |
| `fusion` minus `normal` | -0.001 | -0.029-0.027 |
| `fusion` minus `ultra` | 0.003 | -0.026-0.033 |
| `lite` minus `normal` | -0.005 | -0.021-0.008 |
| `lite` minus `ultra` | -0.001 | -0.018-0.015 |
| `normal` minus `ultra` | 0.003 | -0.012-0.024 |

## Local open-weight reference on the same 64 pilot tasks

| local model | diff-only AUROC |
|---|---:|
| `inkling` | 0.951 |
| `gemma4` | 0.943 |
| `qwen4` | 0.932 |
| `gemma4e` | 0.925 |
| `devstral` | 0.919 |
| `qwen35_9b` | 0.905 |
| `qwen35_4b` | 0.900 |

These reference values are reproducible with `../scripts/check_local_reference.py` from the packaged raw local score rows and pilot oracle mapping.

Worker-visible outputs are in `results/pilot_v2_public_results.jsonl`. Oracle truth joins are intentionally excluded from the public result artifact.
