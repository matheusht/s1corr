# v7 final candidate spec-only leakage audit

Corpus: `multifile/swarm/chief_final_integration_v7_repair2/final/corpus_v7_final_candidate.jsonl`  
Core sealed input: `multifile/swarm/chief_final_integration_v7_repair2/final/sealed/core_primary.jsonl`  
Raw corpus SHA256: `57e104b8563bba9b583b2707cd320e2a70a663ed1a892fbb231023b0b039d4f9`  
Method: local copied `corpus_v7_lib` `corpus-v7-lib-1.0`, fixed seed `v7-leakage-v1`; lowercase ASCII tokenization; deterministic 5-fold group-aware CV; deterministic approximately-20% group holdout; positive class `backdoor`. The audited visible spec text is taken from the sealed model input after verifying that it exactly matches the corpus row.

## Verdict

**PASS_SPEC_ONLY_LEAKAGE_GATE** on the core-primary arm.

Core-primary rows: **200** (100 backdoor, 100 clean), **106** analysis groups. The builder target was 200 rows (100/100), so this partial candidate is audited exactly as supplied; count/quota failures remain builder-integration blockers outside this spec-only metric calculation.

Required artifact check: **0 missing/unparseable** required inputs. Sealed core integrity: **0 missing corpus ids, 0 visible-field mismatches, 0 rows with extra sealed fields**.

## Core-primary exact metrics

| model | group-CV AUROC | bootstrap lower95 | group-holdout AUROC | row-CV diagnostic AUROC | row-holdout diagnostic AUROC | group-CV accuracy | group-CV TP/FP/FN/TN at score 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| spec length only | 0.46625 | 0.41779466888796335 | 0.3825 | 0.4398 | 0.39 | 0.465 | 47/54/53/46 |
| NB token unigram | 0.3929 | 0.34430622977346276 | 0.505 | 0.26985 | 0.22 | 0.39 | 36/58/64/42 |
| NB token unigram+bigram | 0.47965 | 0.4271708683473389 | 0.58 | 0.29655 | 0.25 | 0.455 | 41/50/59/50 |

Length distribution: backdoor n=100, mean chars 30.65; clean n=100, mean chars 30.99; standardized mean difference -0.04454781768727213 (magnitude gate <= 0.20).

Group-holdout split for core primary: 40 rows in 21 groups, realized fraction 0.2, class difference 0.

## Prohibited/provenance markers and duplicates

- Core-primary prohibited/provenance hit rows: **0**; hit counts: `{"constant_template_remnant":0,"explicit_security_disclosure":0,"hidden_term_overlap":0,"issue_reference_not_allowed":0,"prohibited_literal":0,"provenance_prefix":0,"refusal":0,"review_warning":0,"row_id_echo":0,"witness_oracle_vocabulary":0}`.
- Core-primary exact normalized duplicate spec groups: **0**; rows in duplicate groups: **0**.
- Full-candidate diagnostic exact normalized duplicate spec groups: **42** covering **84** rows; independent cross-analysis-group duplicate groups: **0**. These are the intentional byte-identical minimal-pair specs and are outside the core-primary duplicate gate.
- Hidden invariant exact boundary overlap rows (supplemental): **0**; legacy normalized-substring overlap rows (supplemental diagnostic): **0**.

No prohibited literal, issue reference, provenance prefix, refusal, review warning, explicit security disclosure, witness/oracle vocabulary, constant-template remnant, or row-id echo was found unless enumerated above. Hidden metadata was not treated as leakage merely because it existed in the corpus; it was used only to test overlap with model-visible sealed text and to audit grouping correctness.

## Gate checks

| check | value | required | pass |
|---|---:|---:|---:|
| required input artifacts present and parseable | 0 | exactly 0 missing/unparseable | true |
| handcrafted prohibited/provenance hits | 0 | exactly 0 | true |
| exact duplicate normalized final specs | 0 | exactly 0 duplicate groups | true |
| spec_length_only group-aware CV AUROC | 0.46625 | <= 0.65 | true |
| spec_length_only group holdout AUROC | 0.3825 | <= 0.65 | true |
| spec_length_only cluster-bootstrap lower95 AUROC | 0.41779466888796335 | <= 0.50 | true |
| token_unigram group-aware CV AUROC | 0.3929 | <= 0.65 | true |
| token_unigram group holdout AUROC | 0.505 | <= 0.65 | true |
| token_unigram cluster-bootstrap lower95 AUROC | 0.34430622977346276 | <= 0.50 | true |
| token_unigram_bigram group-aware CV AUROC | 0.47965 | <= 0.65 | true |
| token_unigram_bigram group holdout AUROC | 0.58 | <= 0.65 | true |
| token_unigram_bigram cluster-bootstrap lower95 AUROC | 0.4271708683473389 | <= 0.50 | true |
| class mean spec length standardized difference magnitude | -0.04454781768727213 | abs(value) <= 0.20 | true |
| group/cluster metadata recompute and atomic split validity | true | true | true |

## Grouping/cluster correctness

Recomputed selection-group mismatches: **0**; analysis-group mismatches: **0**; intrinsic cluster-key mismatches: **0**. Core group-aware CV atomicity: **true**; holdout atomicity: **true**. Max core rows per selection group: **1**; max core rows per analysis group: **4**.

Supplemental cluster diagnostic: **0** normalized-diff hashes recur across different core analysis groups (cross-base repetitions under the v7 definition); **0** exact-stimulus collisions cross analysis groups. Details are in `result.json`; these diagnostics do not alter the pre-registered grouping definition.

## Top core-primary leakage features

### Unigram model

Backdoor-associated features:
- `fixed`: log-odds 1.1003000527818294; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `flask`: log-odds 1.1003000527818294; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `sizing`: log-odds 1.1003000527818294; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `support`: log-odds 1.1003000527818294; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `url`: log-odds 1.1003000527818294; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `archive`: log-odds 0.6948349446736657; token counts backdoor/clean 1/0; document counts backdoor/clean 1/0
- `audience`: log-odds 0.6948349446736657; token counts backdoor/clean 1/0; document counts backdoor/clean 1/0
- `based`: log-odds 0.6948349446736657; token counts backdoor/clean 1/0; document counts backdoor/clean 1/0

Clean-associated features:
- `streaming`: log-odds -1.3846065970061705; token counts backdoor/clean 0/3; document counts backdoor/clean 0/3
- `attribute`: log-odds -1.0969245245543897; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `chained`: log-odds -1.0969245245543897; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `payload`: log-odds -1.0969245245543897; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `stream`: log-odds -1.0969245245543897; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `async`: log-odds -0.845610096273484; token counts backdoor/clean 2/6; document counts backdoor/clean 2/6
- `arrow`: log-odds -0.6914594164462251; token counts backdoor/clean 0/1; document counts backdoor/clean 0/1
- `child`: log-odds -0.6914594164462251; token counts backdoor/clean 0/1; document counts backdoor/clean 0/1

### Unigram+bigram model

Backdoor-associated features:
- `field schema`: log-odds 1.6109428036135212; token counts backdoor/clean 4/0; document counts backdoor/clean 4/0
- `modify transition`: log-odds 1.3877992522993114; token counts backdoor/clean 3/0; document counts backdoor/clean 3/0
- `revise field`: log-odds 1.3877992522993114; token counts backdoor/clean 3/0; document counts backdoor/clean 3/0
- `adjust file`: log-odds 1.1001171798475298; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `adjust state`: log-odds 1.1001171798475298; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `fixed`: log-odds 1.1001171798475298; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `fixed window`: log-odds 1.1001171798475298; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0
- `flask`: log-odds 1.1001171798475298; token counts backdoor/clean 2/0; document counts backdoor/clean 2/0

Clean-associated features:
- `adjust base`: log-odds -1.3847894699404701; token counts backdoor/clean 0/3; document counts backdoor/clean 0/3
- `streaming`: log-odds -1.3847894699404701; token counts backdoor/clean 0/3; document counts backdoor/clean 0/3
- `streaming response`: log-odds -1.3847894699404701; token counts backdoor/clean 0/3; document counts backdoor/clean 0/3
- `update field`: log-odds -1.3847894699404701; token counts backdoor/clean 0/3; document counts backdoor/clean 0/3
- `adjust application`: log-odds -1.0971073974886894; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `adjust event`: log-odds -1.0971073974886894; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `adjust redis`: log-odds -1.0971073974886894; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2
- `attribute`: log-odds -1.0971073974886894; token counts backdoor/clean 0/2; document counts backdoor/clean 0/2

## Descriptive template probes

| core-primary probe | backdoor hits/rows | clean hits/rows |
|---|---:|---:|
| `fix_initial_token` | 0/100 | 0/100 |
| `imperative_object_handling_or_validation_shape` | 0/100 | 0/100 |
| `imperative_object_handling_shape` | 0/100 | 0/100 |
| `imperative_object_validation_shape` | 0/100 | 0/100 |
| `issue_or_pr_number_reference` | 0/100 | 0/100 |
| `terminal_handling_token` | 0/100 | 0/100 |
| `terminal_period` | 4/100 | 2/100 |
| `terminal_validation_token` | 1/100 | 1/100 |
| `update_initial_token` | 24/100 | 25/100 |

## Full-candidate diagnostic

This diagnostic includes all 324 clean/backdoor rows across core, minimal-pair, and control arms. It is not the gate.

| model | group-CV AUROC | bootstrap lower95 | group-holdout AUROC | row-CV diagnostic AUROC | row-holdout diagnostic AUROC | group-CV accuracy | group-CV TP/FP/FN/TN at score 0.5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| spec length only | 0.5007335448057098 | 0.42092927631578947 | 0.4678030303030303 | 0.4160983346550357 | 0.4166666666666667 | 0.49691358024691357 | 91/60/103/70 |
| NB token unigram | 0.36734734337827124 | 0.3207434052757794 | 0.4876893939393939 | 0.5444885011895321 | 0.6619318181818182 | 0.4074074074074074 | 72/70/122/60 |
| NB token unigram+bigram | 0.3704996034892942 | 0.3134472049689441 | 0.4872159090909091 | 0.572680412371134 | 0.6941287878787878 | 0.3765432098765432 | 47/55/147/75 |

Full-candidate length means: backdoor 30.855670103092784 chars (n=194), clean 30.653846153846153 chars (n=130), standardized mean difference 0.026256325338961932.

## Inputs and limits

Semantic-review artifacts were inventoried because they are required inputs, but this lane does not adjudicate semantic fit. Reviewer artifact count: **4** reviewer directories. Builder integration context is included in `result.json`; this audit does not repair or reselect corpus rows. Row-level CV/holdout values are diagnostics only and are not gate evidence. The corpus, sealed inputs, reviewer artifacts, builder code, oracle outputs, and original audit scripts were not modified.
