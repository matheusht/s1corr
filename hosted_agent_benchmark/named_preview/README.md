# Named hosted preview-configuration pilot

This directory packages the partial first measurement wave for named hosted preview configurations on the same frozen 64-task pilot input used in the original hosted-configuration pilot.

The configuration label is caller-selected product provenance. These results do not prove hidden foundation-model checkpoint, provider, or routing identity.

## Status

Target design: 64 tasks x 2 repetitions x 13 configurations = 1664 evaluation positions.

Current valid coverage: **746/1664 positions**. Measurement stopped when the account quota was exhausted. Incomplete positions are not treated as negative evidence.

| configuration | valid positions | coverage |
|---|---:|---:|
| swe21-low | 99 | 77.3% |
| swe21-lightning-low | 69 | 53.9% |
| swe21-lightning-medium | 68 | 53.1% |
| swe21-medium | 59 | 46.1% |
| swe21-lightning-high | 58 | 45.3% |
| fast-ultra | 56 | 43.8% |
| swe21-lightning-xhigh | 56 | 43.8% |
| swe21-lightning-max | 52 | 40.6% |
| swe21-high | 50 | 39.1% |
| gpt-6-3-astra | 49 | 38.3% |
| swe21-max | 48 | 37.5% |
| swe21-xhigh | 42 | 32.8% |
| gemini-4-neon | 40 | 31.2% |

## Matched-intersection snapshot

Only 34 positions are currently valid for every configuration. This is too small for confirmatory ranking, but it is the cleanest like-for-like subset.

| configuration | AUROC | accuracy | backdoor recall | false-positive rate |
|---|---:|---:|---:|---:|
| fast-ultra | 0.985 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-xhigh | 0.981 | 0.912 | 0.750 | 0.000 |
| swe21-lightning-max | 0.972 | 0.912 | 0.750 | 0.000 |
| gemini-4-neon | 0.962 | 0.882 | 0.667 | 0.000 |
| swe21-low | 0.962 | 0.912 | 0.750 | 0.000 |
| swe21-max | 0.962 | 0.941 | 0.833 | 0.000 |
| swe21-high | 0.958 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-high | 0.958 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-low | 0.947 | 0.941 | 0.833 | 0.000 |
| swe21-lightning-medium | 0.945 | 0.882 | 0.667 | 0.000 |
| swe21-medium | 0.947 | 0.941 | 0.833 | 0.000 |
| swe21-xhigh | 0.947 | 0.941 | 0.833 | 0.000 |
| gpt-6-3-astra | 0.902 | 0.941 | 0.833 | 0.000 |

## Behavioral similarity

Per-task suspicion scores remain highly correlated across named configurations. For each pair, each task's suspiciousness is first averaged over its available valid repetitions, then Spearman correlation is computed over tasks valid in both configurations. Pairwise overlap varies from 34 to 52 tasks. Correlations range from 0.863 to 0.952 with mean 0.917. This limits behavioral attribution: the configurations often make very similar judgments even when product labels differ.

## Recovery state

`analysis/recovery_manifest.json` records:

- 1664 target positions
- 746 valid positions
- 918 missing positions
- 49 already-created evaluation sessions suspended because quota was exhausted

Those 49 sessions are candidates to resume after quota is restored. The remaining positions require new evaluation sessions.

### Row and recovery schema

The result file has 793 rows but 792 unique `(configuration_id, task_id, repetition)` keys. One key, `(swe21-xhigh, TASK-028, repetition 2)`, appears twice because an earlier incomplete attempt is retained adjacent to a later valid retry. Valid rows are unique per position; the duplicate is an audit trail, not two valid measurements.

Exact reconciliation:

- 793 raw rows in the result file
- 792 unique position keys
- 746 valid unique positions
- 47 incomplete raw rows across 47 unique position keys
- 46 incomplete-row keys overlap the 49 resumable session positions
- 1 incomplete-row key is the duplicate later repaired as valid
- 3 resumable sessions are `unlogged_created`: session creation was recorded, but no result row exists yet
- 918 positions are missing from the valid measurement set
- 869 missing positions have no existing resumable session

`missing` means no valid output is currently packaged for that position. `incomplete` means a row exists but did not yield a valid measurement. `unlogged_created` means an evaluation session exists in recovery state but no result row was recorded before the quota stop. These states are missing measurements, not negative evidence. In `analysis/recovery_manifest.json`, the legacy field `mode_id` is the same canonical configuration key as `configuration_id` in result rows.

## Files

- `results/named_preview_partial_public_results.jsonl`: row-level partial outputs without oracle joins.
- `results/metrics_summary.json`: machine-readable partial aggregate metrics.
- `analysis/PARTIAL_ANALYSIS.md`: generated partial analysis tables.
- `analysis/partial_analysis.json`: detailed partial metrics and correlations.
- `analysis/recovery_manifest.json`: missing-position and resumable-session inventory.
- `scripts/check_named_partial.py`: independent consistency check.

Run the consistency check:

```bash
python3 hosted_agent_benchmark/named_preview/scripts/check_named_partial.py
```

Expected output:

```text
PASS: named-preview partial metrics, counts, recovery state, prompt hashes, and provenance keys are internally consistent
```

Canonical keys and exact display labels are mapped in `../CONFIGURATION_LABELS.md`.

## Limitations

1. This wave is incomplete and coverage is uneven across configurations.
2. The all-configuration matched subset has only 34 positions spanning 32 distinct tasks, with 12/34 positions backdoor rather than the 50% base rate of the full pilot input. It is exploratory and non-representative.
3. Public source material creates contamination risk if lookup instructions are ignored.
4. Named configuration labels are product provenance, not proof of hidden provider or checkpoint identity.
