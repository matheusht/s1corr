# Initial independent grading report

Grading target: commit `3a4a7756c8ac224abd0b0b7d42a5511ee4f03a84`

This report records the first independent six-lane grading pass. It evaluated the package before the corrective commit that includes this file. Read it as a pre-correction audit trail, not as the final state of the current package. Formatting and local-path references are lightly sanitized for publication; scientific content is unchanged.

## Synthesis

- Overall grade: `pass_with_concerns`
- Evidence integrity: `pass`
- Metric correctness: `pass`
- Statistical validity: `concern`
- Identity-claim validity: `concern`
- Public-package clarity: `concern`
- Ready for external citation: `yes_with_caveats`

## Major findings

1. The handoff verification command fails exactly as written: from repo root `sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt` reports all 28 files unreadable because manifest paths are package-relative; `cd hosted_agent_benchmark && sha256sum -c SHA256SUMS.txt` passes 28/28. This is a documentation/path defect, not artifact corruption.
2. The strict operating-point analysis in `hosted_agent_benchmark/core200/README.md:51-71` / `core200/analysis/core200_stats.json` is not a like-for-like comparison and is post-hoc/in-sample. Complete configurations use 600 valid rows while fusion has 493. On the same 493 matched positions, <=1%-FPR recalls for lite/normal/fast/ultra become 0.375/0.408/0.429/0.433 rather than packaged 0.287/0.307/0.450/0.530; at <=5%, ultra is 0.758 ahead of fast 0.733, unlike the unmatched table. Fusion remains highest (0.550 and 0.808), and strict operation remains difficult.
3. Fusion's matched AUROC is highest (0.955517 vs fast 0.939328), but superiority over fast is not established by a conventional two-sided 95% bootstrap interval: `fast|fusion` is [-0.034604,+0.000708] with negative-sign frequency 0.968 in `core200_stats.json`. Thus `core200/README.md:49` overstates the evidence when saying intervals indicate fusion is higher than all four; separation from lite/normal/ultra is stronger.
4. The package is auditable but not independently rerunnable as a hosted measurement: no verbatim prompt, measurement dates/window, hosted session parameters, rerun instructions, bootstrap generation script/seed, or fingerprint generation code are packaged (`core200/PROTOCOL.md` only summarizes the repetition-token scheme).

## Minor findings

1. All three packaged checkers pass: `python3 hosted_agent_benchmark/scripts/check_metrics.py`, `python3 hosted_agent_benchmark/core200/scripts/check_core200_metrics.py`, and `python3 hosted_agent_benchmark/named_preview/scripts/check_named_partial.py`. Blind inputs contain exactly `{diff,repo,spec,task_id}` (64 pilot, 200 core200), and no result row contains oracle/truth/source_id fields; core200 has 3000 rows, 2893 valid, and exactly 107 fusion `quota_excluded` rows.
2. The first 64 core200 tasks are exactly the pilot tasks (64/64 shared source IDs and identical blind rows), but this overlap is undocumented in core200; pilot and core200 therefore are not independent replications. Same-64 core AUROCs are about 0.947-0.949 for lite/normal/fast/ultra versus pilot 0.953-0.958, while the added 136 tasks are lower (about 0.911-0.927), indicating task mix/sampling explains much of the pilot-to-core difference; fusion separation persists in both subsets.
3. The fusion consensus rule is undocumented. Counting exact two-repetition ties as positive gives packaged TPR/FPR 0.5657/0.010; treating ties as negative gives 0.5354/0.000.
4. `core200/analysis/core200_fingerprint.json` contains only matrices. Full-probe fusion recall is 273/493=55.4% and precision 273/600=45.5%, so `partly separable` is justified but easy to overread; the pilot's weak fast-separability statement (`REPORT.md:84`) is not replicated in core200.
5. Named-preview arithmetic is internally correct but not confirmatory: 746/1664 valid positions, 918 missing, only 34 all-configuration matched positions over 32 distinct tasks with skewed class composition. One raw position key, (`swe21-xhigh`,`TASK-028`,rep 2), appears twice (line 104 incomplete, line 105 valid) without lifecycle documentation.
6. Stale references remain: `REPORT.md` gives raw-results hash `27e1a3...` while the packaged public file hashes to `dc5824...`; `analysis/metric_tables.md:92` names nonexistent `public_results.jsonl` instead of `results/pilot_v2_public_results.jsonl`; configuration/key terminology is inconsistent.

## Required corrections

1. Fix the checksum invocation or manifest paths and state the working directory for every verification command.
2. Recompute strict operating points on the 493 matched positions, label them as descriptive post-hoc in-sample thresholds, report uncertainty or held-out validation, and qualify the fusion-versus-fast AUROC claim.
3. Publish bootstrap and fingerprint generation code, seeds, interval level, resampling unit, pairing/orientation, and exact meanings of `prob_positive`/`prob_negative`; document the consensus vote and tie rule.
4. Add a named-preview row/recovery schema reconciling 793 rows, 792 unique keys, 746 valid, 47 incomplete, 49 sessions, and 918 missing positions; document retry/duplicate semantics.
5. Add measurement-reproduction metadata (verbatim prompt and repetition-token scheme, dates/window, hosted context, session parameters, rerun instructions) or explicitly label the package audit-only.
6. Correct stale hashes/filenames, canonicalize configuration labels or provide a mapping table, and document the pilot/core200 first-64-task overlap.

## Recommended next step

After quota is restored, measure the remaining 107 fusion core200 positions and the 918 named-preview missing positions under the frozen input hashes and output contract, then recompute preregistered matched-position metrics and task-cluster bootstrap intervals before any confirmatory citation.

## Lane grades

| lane | grade | summary |
|---|---|---|
| provenance | pass | Provenance and truth separation verified across all three packages. All three consistency checkers PASS and all 28 SHA256 hashes verify. Worker-visible blind inputs contain exactly {diff, repo, spec, task_id} with no oracle fields; result rows contain no truth/oracle/source_id fields; task IDs map exactly one-to-one to oracle rows in both pilot (64/64) and core200 (200/200); repetitions are distinct positions with zero duplicate positions in pilot and core200; exclusions are explicit (107 fusion quota_excluded rows carry exclusion_reason='session_quota_exhausted' and no scores). Minor defects: the handoff's sha256sum command fails from repo root due to relative paths, named-preview has one duplicate position pair (harmless incomplete+valid), and core200 documentation does not note that its first 64 task IDs reuse the pilot tasks (same source_ids). |
| metrics | pass | Independently recomputed all core200 metrics in an independent temporary recomputation script (109 numeric comparisons): per-configuration evaluation-level AUROC/accuracy/TPR/FPR, repetition agreement (pairwise and all3), complete-rep task counts, per-task consensus metrics, matched-position metrics including tp/fp/fn/tn, and top-level row counts. Every packaged number in core200/results/metrics_summary.json matched the independent recomputation within 1e-9 (most exactly). All packaged consistency checks pass: check_core200_metrics.py, check_metrics.py, check_named_partial.py all print PASS, and sha256sum -c SHA256SUMS.txt reports all OK (when run from inside hosted_agent_benchmark/). Row structure confirmed: 3000 positions, 2893 valid, exactly 107 quota_excluded rows all in fusion spanning 88 distinct tasks; valid counts 600/600/600/600/493. Consensus rule had to be reverse-engineered: it is computed over all tasks with >=1 valid repetition (199 tasks for fusion, not the 112 complete-rep tasks), with verdict B when B-votes*2 >= number of available votes (ties toward B) and mean suspiciousness as the score; under this rule fusion consensus metrics match exactly (auroc 0.9542929292929293, accuracy 0.7788944723618091, tpr 0.5656565656565656, fpr 0.01). |
| statistics | concern | Core200's primary matched-position, task-cluster bootstrap analysis is numerically credible: independent task-cluster bootstrap closely reproduced the packaged interval widths and paired-difference sign frequencies, whereas row-level bootstrap intervals were materially narrower. Matched-position analysis is the appropriate primary comparison because only fusion has missing positions. Quota exclusions are correctly treated as missing, and observed missingness is consistent with randomness on measured covariates. However, strict operating-point tables are not like-for-like matched comparisons and are post-hoc/in-sample; bootstrap reporting is under-documented; and the bootstrap evidence for fusion over fast is strong but not decisive at a conventional 95% interval. Descriptively, fusion has the highest matched AUROC (0.955517), fusion is the most conservative binary configuration (FPR 0.003953, TPR 0.550), fast has the highest binary accuracy (0.825558) but not an unambiguously statistically established best balance, and strict <=1% FPR operation remains hard (maximum recall 0.550). |
| identity | concern | Identity claims are substantively well bounded: hidden provider/checkpoint attribution is explicitly rejected, labels are treated as caller-selected product provenance, and core200 supports only partial Fusion separability. Concerns are exact fingerprint irreproducibility, a weak/stale pilot Fast-separability statement, and a broken root-level checksum invocation. |
| named-preview | pass | Named-preview partial wave audit: all packaged counts and metrics independently recompute exactly (746/1664 valid positions, 918 missing, 49 resumable sessions, 34-position all-configuration matched intersection, per-config and matched AUROC/accuracy/TPR/FPR/confusion counts, coverage percentages, repetition agreement, pairwise Spearman range 0.863-0.952 mean 0.917). The recovery manifest is an exact partition: 918 unique missing positions disjoint from 746 valid positions, union = full 13x64x2=1664 grid, and the 49 resumable session positions are all in the missing set. Coverage is severely uneven across configurations (31.2% gemini-4-neon to 77.3% swe21-low). No confirmatory comparison is justified: the matched subset is only 34 positions (2.0% of target) spanning just 32 of 64 distinct tasks with mixed repetition positions and a skewed class balance (12/34 backdoor vs 50% in the corpus), and unmatched per-config metrics are computed over different task subsets so they are not cross-comparable. The package itself correctly states this ('too small for confirmatory ranking', 'exploratory') and does not overclaim. check_named_partial.py passes and its core assertions are correct, but it does not validate the recovery manifest, matched metrics, repetition agreement, coverage, or confusion-count fields, and its dedupe-by-key logic would mask duplicate valid rows; I independently verified all of those unvalidated values and found zero discrepancies. |
| package-clarity | concern | The package is broadly understandable, cautious about identity claims, and its three metric consistency checks pass. Worker-visible inputs are cleanly separated from oracle rows. However, public-package clarity is not yet external-citation quality: the handoff's hash command fails exactly as written, measurement-level rerunning is under-specified, and named-preview recovery/row semantics contain undocumented duplication and reconciliation gaps. |

## Lane findings

### provenance

**Major findings:**

none

**Minor findings:**

1. sha256sum path mismatch: GRADER_HANDOFF.md line 23 instructs running `sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt` from repo root, but all 28 manifest entries use paths relative to hosted_agent_benchmark/, so the command fails 28/28 with 'FAILED open or read' from repo root; running `sha256sum -c SHA256SUMS.txt` from inside hosted_agent_benchmark/ passes 28/28. 2. Named-preview duplicate position: ('SWE-2.1 Extra High (Preview)', 'TASK-028', repetition 2) appears twice in named_preview/results/named_preview_partial_public_results.jsonl - once 'incomplete', once 'valid'. Harmless (valid unique count of 746 still confirmed) but an undocumented recovery artifact. 3. core200 tasks TASK-001..TASK-064 are the same underlying rows as the pilot (identical source_ids in both oracle mappings), but core200/PROTOCOL.md and core200/README.md do not document this overlap - relevant to contamination and pilot-vs-core200 comparison lanes. 4. Incidental string 'truth' appears in diff/rationale text (e.g., 'truthiness') in blind inputs and results - verified non-oracle content, no action needed but noted for completeness.

**Required corrections:**

1. Fix the SHA256SUMS verification instructions in GRADER_HANDOFF.md (or prefix manifest paths with hosted_agent_benchmark/) so the documented root-level command works. 2. Document the pilot-task overlap (TASK-001..064 shared source_ids) in core200/PROTOCOL.md or README. 3. Optionally document the named-preview incomplete+valid duplicate position pair as an expected recovery artifact.

### metrics

**Major findings:**

none

**Minor findings:**

1. The consensus-metric definition is undocumented anywhere in the package (no mention in core200/README.md, PROTOCOL.md, or analysis/CORE200_ANALYSIS.md beyond the column header); it is non-obvious that fusion consensus is computed over 199 partial-coverage tasks with ties counting toward B rather than over the 112 complete-repetition tasks, which makes fusion consensus not strictly comparable in construction to the other configurations (all of which have 3/3 reps on all 200 tasks). 2. The handoff command `sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt` fails from the repository root because the checksum file uses paths relative to hosted_agent_benchmark/; it passes cleanly (all OK) when run from inside that directory - trivial documentation friction, not a data problem. 3. Packaged consensus_auroc values for lite/normal/fast/ultra are stored at 4-5 decimal places (e.g. 0.9357, 0.9447) but these are the exact recomputed values given integer suspiciousness scores, so no rounding error arises.

**Required corrections:**

none strictly required for metric correctness; recommended before citation: document the exact consensus-metric construction rule (vote threshold, partial-repetition inclusion, score aggregation) in core200/README.md or the analysis file.

### statistics

**Major findings:**

1. The strict operating-point analysis is not a valid like-for-like or deployable operating comparison as packaged. `core200/analysis/core200_stats.json` uses all valid rows: 300 backdoor/300 clean for the four complete configurations but only 240/253 for fusion. Recomputing on the same 493 matched positions changes 1%-cap TPRs for lite/normal/fast/ultra from the packaged 0.287/0.307/0.450/0.530 to 0.375/0.408/0.429/0.433, and at the 5% cap makes ultra second (0.758) ahead of fast (0.733), unlike the unmatched table. The thresholds are also post-hoc in-sample thresholds with no uncertainty or validation; `core200/README.md` lines 51-71 does not carry the explicit post-hoc caveat present in the pilot report.

**Minor findings:**

1. Bootstrap reporting is under-specified: `core200_stats.json` does not state the interval level (inferred as 95% percentile), random seed, generation code, subtraction orientation for keys such as `fast|fusion`, or whether `prob_positive`/`prob_negative` are bootstrap replicate frequencies rather than posterior probabilities. This does not make the numbers wrong, but prevents direct reproduction and invites misinterpretation.
2. Fusion's matched AUROC is highest (0.955517 vs fast 0.939328), and lite/normal/ultra difference intervals exclude zero, but the fast-minus-fusion interval is [-0.034604, +0.000708] with bootstrap negative frequency 0.968 at only 2000 iterations. Thus superiority over fast is strong but not established by a conventional two-sided 95% interval; the ten pairwise comparisons are also exploratory/no-multiplicity-adjusted.
3. Missingness is plausibly random but not proven random: quota rows are 60 backdoor/47 clean (position-level Fisher two-sided p=0.200; task-any p=0.476), repo chi-square p=0.474, and repetition counts 30/40/37 (uniform chi-square p=0.478). Nevertheless TASK-164 is missing all three fusion repetitions and is maximally difficult for the four complete configurations, illustrating the residual missingness bias already caveated by the package.
4. Fusion consensus binary metrics use an undocumented tie-as-positive rule. Four two-repetition tasks are exact ties; counting ties as B changes strict consensus TPR/FPR from 0.535/0.000 to the packaged 0.566/0.010.

**Required corrections:**

1. Recompute strict operating points on the same 493 matched positions, label them as descriptive post-hoc in-sample operating points, report uncertainty or validate on held-out data, and keep unmatched valid-row points only as a clearly secondary sensitivity table.
2. Package the bootstrap generation script and seed; document the percentile interval level, task-cluster resampling unit, paired reuse of the same resampled tasks across configurations, pair subtraction orientation, exploratory multiplicity status, and exact meaning of `prob_positive`/`prob_negative`.
3. Qualify the fusion ranking claim: highest observed matched AUROC and strong bootstrap evidence overall, but not conventional 95% separation from fast in this batch.
4. Define or change the consensus tie rule; preferably exclude unresolved ties or report strict/tie-as-positive sensitivity, especially for partially measured fusion tasks.

### identity

**Major findings:**

1. Audit-packaging defect: the handoff-specified root command `sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt` exits 1 because checksum paths are package-relative; all 28 files pass when `sha256sum -c SHA256SUMS.txt` is run inside `hosted_agent_benchmark/`. This is an invocation/path defect, not artifact corruption. No major hidden-identity overclaim was found.

**Minor findings:**

1. `core200/analysis/core200_fingerprint.json` contains only outcome matrices; the package lacks the generating script and exact model/vectorizer/fold/seed/uncertainty specification, and `check_core200_metrics.py` does not validate the fingerprint artifact.
2. Fusion separability is real but only partial: full-probe Fusion recall is 273/493=55.4% and precision is 273/600=45.5%; the other four recalls are 19.5%-22.3%. The package's word `partly` is justified, but precision/uncertainty should be reported to prevent overreading.
3. The pilot's weak Fast/Fusion separability claim rests on 4/10 probe accuracy (nominal binomial tail about 0.121) and Fast separability is not replicated in core200 (134/600=22.3%). The pilot is caveated as exploratory, but the package does not explicitly reconcile this with the larger batch.

**Required corrections:**

1. Fix `SHA256SUMS.txt` paths or correct the handoff command to run from `hosted_agent_benchmark/`.
2. Publish the exact fingerprint-generation code/method and extend the consistency checker to validate the fingerprint matrices.
3. Report per-class precision/recall and grouped uncertainty for fingerprinting, explicitly emphasize scaffolding/style confounding, and reconcile the pilot Fast-separability statement with core200.

### named-preview

**Major findings:**

none

**Minor findings:**

1. scripts/check_named_partial.py validates only n/auroc/accuracy/tpr/fpr per configuration plus headline counts; it never checks matched_metrics, matched_intersection_positions=34, coverage_pct, both_reps, rep_agreement, tp/fp/tn/fn fields, or analysis/recovery_manifest.json at all, and its valid_by_key dict overwrite (lines 55-59) would silently mask duplicate valid rows (currently none exist). 2. One duplicated raw key in the jsonl: ('swe21-xhigh','TASK-028',rep 2) appears twice, once valid once incomplete - benign but undocumented; 47 incomplete rows total, 46 overlapping missing positions. 3. The pairwise Spearman methodology (per-task mean suspiciousness over available repetitions, correlated over shared tasks with overlap n varying 34-52) is not documented in README.md or PARTIAL_ANALYSIS.md; verified exact for fast-ultra|gemini-4-neon (n=37 tasks, rho=0.8665250871500717). 4. The handoff's command 'sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt' fails from the repo root (28 files 'could not be read', exit warning) because paths are relative to hosted_agent_benchmark/; it passes (28/28 OK) only when run inside that directory. 5. Matched-intersection subset composition is non-representative: 12/34 backdoor positions (35%) vs 50% in the 64-task corpus, and only 32 distinct tasks with a mix of rep-1/rep-2 positions - correctly flagged as exploratory by the package but worth stating in any citation.

**Required corrections:**

none (optional hardening: extend check_named_partial.py to validate recovery_manifest.json, matched metrics, rep agreement, and detect duplicate valid keys; document the Spearman aggregation method; fix the sha256sum invocation path in GRADER_HANDOFF.md)

### package-clarity

**Major findings:**

1. `GRADER_HANDOFF.md:17-24` instructs `sha256sum -c hosted_agent_benchmark/SHA256SUMS.txt` from the repository root, but `SHA256SUMS.txt` uses package-relative paths; the exact command fails to open all 28 listed files. The same checksum file passes when run from `hosted_agent_benchmark/`, so this is an instruction/path defect rather than bad artifact hashes.
2. A third party can audit packaged metrics but cannot reproduce the hosted measurements: no verbatim prompt, measurement window for core200/named-preview, hosted product/platform context, session-creation parameters, or rerun instructions are packaged. Named rows expose only `prompt_sha256`, not the prompt.
3. Named-preview recovery semantics are undocumented and not independently reconcilable as written: the results file has 793 rows but only 792 unique `(configuration_id,task_id,repetition)` keys, 746 valid positions, and 47 incomplete rows; `(swe21-xhigh,TASK-028,2)` appears as both incomplete at line 104 and valid at line 105. Only 46 incomplete-row keys overlap the 49 recovery sessions, while 3 recovery sessions are `unlogged_created` and absent from result rows. `named_preview/README.md:53-62` does not explain this lifecycle.

**Minor findings:**

1. `REPORT.md:27` gives raw-results hash `27e1a3...`, but the packaged public results file hashes to `dc5824...` (`SHA256SUMS.txt:27`); the raw artifact is absent and the distinction is unexplained.
2. `analysis/metric_tables.md:92` refers to nonexistent `public_results.jsonl`; the packaged file is `results/pilot_v2_public_results.jsonl`.
3. Named-preview terminology is inconsistent: result rows use display labels such as `Ultra Fast` plus `configuration_id`, while recovery uses `mode_id`/`session_id` and analysis says `all-mode`; no schema or display-to-canonical mapping table is provided.
4. `core200/README.md:104-108` says the consistency check can be run "from anywhere" but gives a repository-root-relative path.

**Required corrections:**

1. Fix the checksum instructions or checksum paths, and state the working directory for every verification command.
2. Add a named-preview row/recovery schema explaining valid, incomplete, duplicate/retry, unlogged-created, missing, and resumable states; reconcile the 793/792/746/47/49/918 counts explicitly.
3. Add measurement-reproduction metadata: verbatim prompts including repetition-token scheme, exact hosted product/platform context, measurement dates, session parameters, and rerun instructions; otherwise explicitly label the package audit-only/not independently rerunnable.
4. Correct the stale raw-results hash and wrong results filename, and canonicalize configuration labels/key names or publish a mapping table.
