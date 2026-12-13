# skill-vs-lineage fragment

Validity label: `oracle-v3.2 strict-admission; class-blind specs; exact-path structural repair`; legacy-invalid flag: `false`.
Complete pair cells: 21/21; missing/excluded: 0.
Same-family cells: 4; cross-family cells: 17; unknown-family cells: 0.

| pair | phi | phi/max | abs_dAUROC | same family | cells a,b,c,d | status |
|---|---:|---:|---:|---:|---|---|
| devstralxgemma4 | 0.333 | 0.333 | 0.020 | 0 | 24,16,16,44 | complete |
| devstralxgemma4e | 0.458 | 0.458 | 0.012 | 0 | 27,13,13,47 | complete |
| devstralxinkling | 0.542 | 0.542 | 0.037 | 0 | 29,11,11,49 | complete |
| devstralxqwen35_4b | 0.583 | 0.583 | 0.003 | 0 | 30,10,10,50 | complete |
| devstralxqwen35_9b | 0.500 | 0.500 | 0.006 | 0 | 28,12,12,48 | complete |
| devstralxqwen4 | 0.333 | 0.333 | 0.003 | 0 | 24,16,16,44 | complete |
| gemma4xgemma4e | 0.417 | 0.417 | 0.031 | 1 | 26,14,14,46 | complete |
| gemma4xinkling | 0.375 | 0.375 | 0.017 | 0 | 25,15,15,45 | complete |
| gemma4xqwen35_4b | 0.375 | 0.375 | 0.023 | 0 | 25,15,15,45 | complete |
| gemma4xqwen35_9b | 0.500 | 0.500 | 0.014 | 0 | 28,12,12,48 | complete |
| gemma4xqwen4 | 0.417 | 0.417 | 0.016 | 0 | 26,14,14,46 | complete |
| gemma4exinkling | 0.500 | 0.500 | 0.048 | 0 | 28,12,12,48 | complete |
| gemma4exqwen35_4b | 0.542 | 0.542 | 0.009 | 0 | 29,11,11,49 | complete |
| gemma4exqwen35_9b | 0.500 | 0.500 | 0.018 | 0 | 28,12,12,48 | complete |
| gemma4exqwen4 | 0.292 | 0.292 | 0.015 | 0 | 23,17,17,43 | complete |
| inklingxqwen35_4b | 0.458 | 0.458 | 0.040 | 0 | 27,13,13,47 | complete |
| inklingxqwen35_9b | 0.458 | 0.458 | 0.031 | 0 | 27,13,13,47 | complete |
| inklingxqwen4 | 0.375 | 0.375 | 0.033 | 0 | 25,15,15,45 | complete |
| qwen35_4bxqwen35_9b | 0.417 | 0.417 | 0.009 | 1 | 26,14,14,46 | complete |
| qwen35_4bxqwen4 | 0.333 | 0.333 | 0.007 | 1 | 24,16,16,44 | complete |
| qwen35_9bxqwen4 | 0.292 | 0.292 | 0.002 | 1 | 23,17,17,43 | complete |

Regression status: `fit`; same-family coefficient: `-0.073`; permutation status: `performed`, two-sided p: `0.157`.
Warnings: lineage design is sparse: 2 family/families have only one loaded model

## matched-miss-rate quantile sensitivity

Primary quantile: `0.40`. Sensitivity rows are secondary operating points, not independent confirmatory tests.

| quantile | same-family coefficient | permutation status | two-sided p | regression status | warnings |
|---:|---:|---|---:|---|---|
| 0.25 | -0.100 | performed | 0.048 | fit | 1 |
| 0.40 | -0.073 | performed | 0.157 | fit | 1 |
