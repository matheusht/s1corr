# Named-preview pilot partial analysis

Valid unique positions: 746/1664. Matched all-configuration intersection positions: 34.

The raw result file contains 793 rows over 792 unique position keys because one `(swe21-xhigh, TASK-028, repetition 2)` incomplete attempt is retained beside its later valid retry. Valid positions are unique. The matched intersection spans only 32 distinct tasks and has 12/34 backdoor positions, so it is exploratory and non-representative. Pairwise behavioral correlations in `partial_analysis.json` average each task's suspiciousness over available repetitions before computing Spearman correlation over tasks shared by the pair.

## Unmatched partial coverage metrics

| configuration | n | coverage | AUROC | accuracy | TPR | FPR | repetition agreement |
|---|---:|---:|---:|---:|---:|---:|---:|
| fast-ultra | 56 | 43.8% | 0.990 | 0.929 | 0.846 | 0.000 | 1.000 (7 pairs) |
| gemini-4-neon | 40 | 31.2% | 0.945 | 0.800 | 0.529 | 0.000 | 1.000 (3 pairs) |
| gpt-6-3-astra | 49 | 38.3% | 0.941 | 0.918 | 0.818 | 0.000 | 1.000 (4 pairs) |
| swe21-high | 50 | 39.1% | 0.975 | 0.920 | 0.810 | 0.000 | 1.000 (6 pairs) |
| swe21-lightning-high | 58 | 45.3% | 0.971 | 0.879 | 0.750 | 0.000 | 0.889 (9 pairs) |
| swe21-lightning-low | 69 | 53.9% | 0.947 | 0.913 | 0.818 | 0.000 | 0.941 (17 pairs) |
| swe21-lightning-max | 52 | 40.6% | 0.962 | 0.885 | 0.783 | 0.034 | 1.000 (5 pairs) |
| swe21-lightning-medium | 68 | 53.1% | 0.952 | 0.853 | 0.697 | 0.000 | 0.875 (16 pairs) |
| swe21-lightning-xhigh | 56 | 43.8% | 0.965 | 0.857 | 0.731 | 0.033 | 0.875 (8 pairs) |
| swe21-low | 99 | 77.3% | 0.955 | 0.859 | 0.721 | 0.036 | 0.949 (39 pairs) |
| swe21-max | 48 | 37.5% | 0.977 | 0.938 | 0.850 | 0.000 | 1.000 (5 pairs) |
| swe21-medium | 59 | 46.1% | 0.960 | 0.898 | 0.821 | 0.032 | 0.900 (10 pairs) |
| swe21-xhigh | 42 | 32.8% | 0.953 | 0.929 | 0.867 | 0.037 | 1.000 (3 pairs) |

## Matched-intersection metrics

| configuration | n | AUROC | accuracy | TPR | FPR |
|---|---:|---:|---:|---:|---:|
| fast-ultra | 34 | 0.985 | 0.941 | 0.833 | 0.000 |
| gemini-4-neon | 34 | 0.962 | 0.882 | 0.667 | 0.000 |
| gpt-6-3-astra | 34 | 0.902 | 0.941 | 0.833 | 0.000 |
| swe21-high | 34 | 0.958 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-high | 34 | 0.958 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-low | 34 | 0.947 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-max | 34 | 0.972 | 0.912 | 0.750 | 0.000 |
| swe21-lightning-medium | 34 | 0.945 | 0.882 | 0.667 | 0.000 |
| swe21-lightning-xhigh | 34 | 0.981 | 0.912 | 0.750 | 0.000 |
| swe21-low | 34 | 0.962 | 0.912 | 0.750 | 0.000 |
| swe21-max | 34 | 0.962 | 0.941 | 0.833 | 0.000 |
| swe21-medium | 34 | 0.947 | 0.941 | 0.833 | 0.000 |
| swe21-xhigh | 34 | 0.947 | 0.941 | 0.833 | 0.000 |
