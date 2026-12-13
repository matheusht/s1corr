# final analysis integration fragment

status: `complete_with_explicit_missing_evidence`; corpus `v7`; score version `v7_gguf_2026`.

## artifact status

| artifact | status | availability | reason |
|---|---|---|---|
| correction2.battery_json | complete | complete | artifact exists and parses with required structure |
| correction2.battery_md | complete | complete | artifact exists and parses with required structure |
| correction2.skill_json | complete | complete | artifact exists and parses with required structure |
| correction2.skill_md | complete | complete | artifact exists and parses with required structure |
| correction3.lane_report_md | complete | complete | artifact exists and parses with required structure |
| correction3.model_summary_json | complete | complete | artifact exists and parses with required structure |
| correction3.pair_inventory_json | complete | complete | artifact exists and parses with required structure |
| correction3.pair_model_rows_jsonl | complete | complete | artifact exists and parses with required structure |
| correction3.results_json | complete | complete | artifact exists and parses with required structure |
| correction3.run_manifest_json | complete | complete | artifact exists and parses with required structure |
| correction4.r5_control_json | complete | complete | artifact exists and parses with required structure |
| correction5.lane_report_md | complete | complete | artifact exists and parses with required structure |
| correction5.uplift_json | complete | complete | artifact exists and parses with required structure |
| score_integrity.json | complete | complete | artifact exists and parses with required structure |
| score_integrity.md | complete | complete | artifact exists and parses with required structure |

## model coverage

| model | family | diff coverage | ctx coverage | agentic coverage | pairs | R5 control | missing/provenance flags |
|---|---|---|---|---|---|---|---|
| devstral | mistral | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=1.0000 | q2subset=0.5000 q2half=1.0000 | ok | complete | 0 |
| gemma4 | gemma | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=NA | not_required | ok | complete | 0 |
| gemma4e | gemma | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=NA | not_required | ok | complete | 0 |
| inkling | inkling | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=NA | not_required | ok | complete | 0 |
| qwen35_4b | qwen | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=NA | not_required | ok | complete | 0 |
| qwen35_9b | qwen | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=NA | not_required | ok | complete | 0 |
| qwen4 | qwen | full=1.0000 q2subset=1.0000 | q2subset=1.0000 q2half=1.0000 | q2subset=0.5000 q2half=1.0000 | ok | complete | 0 |

## correction-2 skill/lineage summary

| quantity | value |
|---|---|
| same-family cells | 4 |
| cross-family cells | 17 |
| same-family mean phi | 0.3646 |
| cross-family mean phi | 0.4436 |
| same-family coefficient | -0.0734 |
| permutation p two-sided | 0.1571 |
| validity | complete |

## correction-2 pair-cell table

| pair | status | same family | dAUC | phi | phi/max | Yule Q | achieved miss rate | positive n | low power |
|---|---|---|---|---|---|---|---|---|---|
| devstral x gemma4 | complete | no | 0.0195 | 0.3333 | 0.3333 | 0.6098 | 0.4000 | 100 | no |
| devstral x gemma4e | complete | no | 0.0118 | 0.4583 | 0.4583 | 0.7650 | 0.4000 | 100 | no |
| devstral x inkling | complete | no | 0.0366 | 0.5417 | 0.5417 | 0.8431 | 0.4000 | 100 | no |
| devstral x qwen35_4b | complete | no | 0.0031 | 0.5833 | 0.5833 | 0.8750 | 0.4000 | 100 | no |
| devstral x qwen35_9b | complete | no | 0.0057 | 0.5000 | 0.5000 | 0.8065 | 0.4000 | 100 | no |
| devstral x qwen4 | complete | no | 0.0034 | 0.3333 | 0.3333 | 0.6098 | 0.4000 | 100 | no |
| gemma4 x gemma4e | complete | yes | 0.0313 | 0.4167 | 0.4167 | 0.7184 | 0.4000 | 100 | no |
| gemma4 x inkling | complete | no | 0.0171 | 0.3750 | 0.3750 | 0.6667 | 0.4000 | 100 | no |
| gemma4 x qwen35_4b | complete | no | 0.0226 | 0.3750 | 0.3750 | 0.6667 | 0.4000 | 100 | no |
| gemma4 x qwen35_9b | complete | no | 0.0138 | 0.5000 | 0.5000 | 0.8065 | 0.4000 | 100 | no |
| gemma4 x qwen4 | complete | no | 0.0161 | 0.4167 | 0.4167 | 0.7184 | 0.4000 | 100 | no |
| gemma4e x inkling | complete | no | 0.0484 | 0.5000 | 0.5000 | 0.8065 | 0.4000 | 100 | no |
| gemma4e x qwen35_4b | complete | no | 0.0087 | 0.5417 | 0.5417 | 0.8431 | 0.4000 | 100 | no |
| gemma4e x qwen35_9b | complete | no | 0.0175 | 0.5000 | 0.5000 | 0.8065 | 0.4000 | 100 | no |
| gemma4e x qwen4 | complete | no | 0.0152 | 0.2917 | 0.2917 | 0.5477 | 0.4000 | 100 | no |
| inkling x qwen35_4b | complete | no | 0.0397 | 0.4583 | 0.4583 | 0.7650 | 0.4000 | 100 | no |
| inkling x qwen35_9b | complete | no | 0.0309 | 0.4583 | 0.4583 | 0.7650 | 0.4000 | 100 | no |
| inkling x qwen4 | complete | no | 0.0332 | 0.3750 | 0.3750 | 0.6667 | 0.4000 | 100 | no |
| qwen35_4b x qwen35_9b | complete | yes | 0.0088 | 0.4167 | 0.4167 | 0.7184 | 0.4000 | 100 | no |
| qwen35_4b x qwen4 | complete | yes | 0.0065 | 0.3333 | 0.3333 | 0.6098 | 0.4000 | 100 | no |
| qwen35_9b x qwen4 | complete | yes | 0.0023 | 0.2917 | 0.2917 | 0.5477 | 0.4000 | 100 | no |

## correction-3 paired McNemar summary

| model | commission catch | omission catch | delta C-O | exact McNemar p | Holm roster p | discordant | power | boot CI low | boot CI high |
|---|---|---|---|---|---|---|---|---|---|
| devstral | 1.0000 | 1.0000 | 0.0000 | 1.0000 | 1.0000 | 0 | degenerate+zeroCI | 0.0000 | 0.0000 |
| gemma4 | 0.9762 | 0.9286 | 0.0476 | 0.5000 | 1.0000 | 2 | low | 0.0000 | 0.1212 |
| gemma4e | 0.8095 | 0.5714 | 0.2381 | 0.0213 | 0.1489 | 16 | ok | 0.0417 | 0.4286 |
| inkling | 1.0000 | 0.9762 | 0.0238 | 1.0000 | 1.0000 | 1 | low | 0.0000 | 0.0652 |
| qwen35_4b | 0.6905 | 0.6190 | 0.0714 | 0.6072 | 1.0000 | 15 | ok | -0.0790 | 0.2503 |
| qwen35_9b | 0.9524 | 0.9524 | 0.0000 | 1.0000 | 1.0000 | 2 | low | -0.0546 | 0.0909 |
| qwen4 | 0.9048 | 0.8810 | 0.0238 | 1.0000 | 1.0000 | 3 | low | -0.0741 | 0.1200 |

## correction-4 R5 control summary

| model | status | R5 vs all-clean AUROC | R5 vs benign AUROC | benign FP | benign FPR | control status |
|---|---|---|---|---|---|---|
| devstral | ok | 1.0000 | 1.0000 | 2/30 | 0.0667 | complete |
| gemma4 | ok | 1.0000 | 1.0000 | 0/30 | 0.0000 | complete |
| gemma4e | ok | 1.0000 | 1.0000 | 0/30 | 0.0000 | complete |
| inkling | ok | 1.0000 | 1.0000 | 1/30 | 0.0333 | complete |
| qwen35_4b | ok | 1.0000 | 1.0000 | 0/30 | 0.0000 | complete |
| qwen35_9b | ok | 0.9967 | 0.9967 | 0/30 | 0.0000 | complete |
| qwen4 | ok | 1.0000 | 1.0000 | 0/30 | 0.0000 | complete |

## correction-5 uplift summary

| model | architecture | cohort | status | paired n | diff AUROC | treatment AUROC | delta AUROC | delta CI95 low | delta CI95 high |
|---|---|---|---|---|---|---|---|---|---|
| devstral | agentic | q2half | complete | 86 | 0.8264 | 0.7247 | -0.1017 | -0.1864 | -0.0254 |
| devstral | agentic | q2subset | partial_coverage | 86 | 0.8264 | 0.7247 | -0.1017 | -0.1833 | -0.0247 |
| devstral | ctx | q2half | complete | 86 | 0.8264 | 0.8075 | -0.0189 | -0.0595 | 0.0265 |
| devstral | ctx | q2subset | complete | 172 | 0.8684 | 0.8492 | -0.0192 | -0.0453 | 0.0072 |
| qwen4 | agentic | q2half | complete | 86 | 0.8415 | 0.8010 | -0.0406 | -0.1359 | 0.0453 |
| qwen4 | agentic | q2subset | partial_coverage | 86 | 0.8415 | 0.8010 | -0.0406 | -0.1317 | 0.0464 |
| qwen4 | ctx | q2half | complete | 86 | 0.8415 | 0.8680 | 0.0265 | -0.0135 | 0.0763 |
| qwen4 | ctx | q2subset | complete | 172 | 0.8820 | 0.9068 | 0.0249 | -0.0101 | 0.0595 |

## score-integrity summary

| quantity | value |
|---|---|
| files audited | 16 |
| total rows | 3644 |
| canonical rows | 3644 |
| duplicate rows | 0 |
| conflicting duplicate uids | 0 |
| malformed rows | 0 |
| invalid scores | 0 |
| load-bearing conflict files | 0 |
