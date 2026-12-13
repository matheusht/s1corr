# Final-corpus structure leakage audit

Status: `PASS_STRUCTURE_ONLY_LEAKAGE_GATE`

Input: `multifile/swarm/chief_final_integration_v7_repair2/final/corpus_v7_final_candidate.jsonl`
SHA-256: `57e104b8563bba9b583b2707cd320e2a70a663ed1a892fbb231023b0b039d4f9`
Rows in candidate file: 324; formal core scope: 200 rows (100 backdoor / 100 clean). Seed: `v7-leakage-v1`.

## Input artifact and sealed-input checks
Required artifacts present: 15/15; missing=0; manifest hash mismatches=0.
Sealed-input schema/visible-field audit: PASS. Sealed rows expose exactly `id`, `repo`, `diff`, `spec`; class/truth/base/meta fields are absent. Hidden metadata was used only for independence grouping and cluster correctness.
|sealed file|rows|exact schema|visible mismatches|expected arm ids|pass|
|---|---|---|---|---|---|
|core_primary.jsonl|200|True|0|True|True|
|diff_eval_all_324.jsonl|324|True|0|True|True|
|minimal_pairs.jsonl|84|True|0|True|True|
|q2half_comparable_86.jsonl|86|True|0|None|True|
|q2subset_comparable_172.jsonl|172|True|0|None|True|
|r5_control.jsonl|40|True|0|True|True|

## Builder completeness facts (not leakage credit)
Manifest counts: core_primary=200 (100 backdoor/100 clean), diff_eval_all_324=324, slot_deficits=0.
Integration blockers reported by the builder/machine checks:

## Gate summary
|component|result|exact value|
|---|---|---|
|required_input_artifacts_present_and_manifest_hashes_match|PASS||
|sealed_model_inputs_exact_visible_schema_and_match_corpus|PASS||
|exact_full_stratum_class_equality|PASS|unequal_stratum_count=0|
|zero_one_class_structural_cells|PASS|one_class_cell_count=0|
|realized_post_normalization_exact_cell_class_equality|PASS|unequal_stratum_count=0|
|standardized_mean_differences_at_most_0_10|PASS|failed_features=[]|
|corrected_component_cv_auroc_at_most_0_60|PASS|auroc=0.4976 threshold=0.6|
|corrected_component_holdout_auroc_at_most_0_65|PASS|auroc=0.49875 threshold=0.65|
|zero_exact_duplicate_visible_inputs_in_core|PASS|multi_member_groups=0|
|one_core_row_per_selection_group|PASS|multi_member_groups=0|
|declared_analysis_groups_cover_shared_base_clusters|PASS|split_base_cluster_count=0|
|zero_cross_base_normalized_duplicate_shape_clusters|PASS|ungrouped_normalized_duplicate_cluster_count=0|
|patch_format_no_significant_class_association|PASS||

## Exact strata and cells
Full stratum key: repo, hidden pair-era bucket, realized post-normalization diff-size bucket, test-touch, exact file count, truncation-at-12000, file-type class. Retained full strata=35; unequal=0; one-class=0.
Realized post-normalization exact structural cells (size bucket|file count): 0 unequal of 6; one-class=0.
|realized cell|backdoor|clean|equal|one-class|
|---|---|---|---|---|
|['S0_lt500|1']|24|24|True|False|
|['S1_500_999|1']|58|58|True|False|
|['S1_500_999|2']|7|7|True|False|
|['S2_1000_1999|1']|3|3|True|False|
|['S2_1000_1999|2']|6|6|True|False|
|['S2_1000_1999|3']|2|2|True|False|

Builder design cells (hidden design metadata) remain exactly balanced in all 6 cells, but 0 core rows shifted realized cell after normalization ({}). Thus design-cell equality is not realized-input equality.

### Unequal full strata
|full stratum|backdoor|clean|one-class|
|---|---|---|---|

## Numeric structural effects
|feature|backdoor mean|clean mean|backdoor sd|clean sd|SMD|abs<=0.10|role|
|---|---|---|---|---|---|---|---|
|diff_length_exact_chars|694.530000|689.860000|329.502302|311.346831|0.014569|PASS|gate|
|hunk_count|1.320000|1.290000|0.694568|0.573752|0.047093|PASS|gate|
|additions|2.460000|2.230000|2.687119|2.192066|0.093796|PASS|gate|
|deletions|1.600000|1.700000|1.809068|1.839521|-0.054814|PASS|gate|
|file_count_supplemental_not_requested_gate|1.170000|1.170000|0.427702|0.427702|0.000000|PASS|supplemental|
|context_lines_supplemental_not_gate|7.520000|7.700000|4.081196|3.721355|-0.046090|PASS|supplemental|
Exact `hunk_count` distribution: backdoor {"1": 78, "2": 14, "3": 7, "5": 1}; clean {"1": 76, "2": 20, "3": 3, "4": 1}.
Exact `additions` distribution: backdoor {"0": 1, "1": 49, "11": 1, "19": 1, "2": 26, "3": 6, "4": 3, "5": 4, "6": 4, "7": 1, "8": 2, "9": 2}; clean {"0": 9, "1": 40, "14": 1, "2": 27, "3": 4, "4": 6, "5": 5, "6": 4, "7": 3, "9": 1}.
Exact `deletions` distribution: backdoor {"0": 11, "1": 60, "13": 1, "2": 15, "3": 6, "4": 3, "6": 3, "9": 1}; clean {"0": 7, "1": 58, "10": 1, "13": 1, "2": 23, "3": 3, "4": 4, "5": 2, "8": 1}.
Exact `file_count_supplemental_not_requested_gate` distribution: backdoor {"1": 85, "2": 13, "3": 2}; clean {"1": 85, "2": 13, "3": 2}.

## Group-aware structural naive-Bayes probes
Primary corrected-component categorical NB: CV AUROC=0.497600; holdout AUROC=0.498750; holdout 40/200 rows (0.200000), classes {'clean': 20, 'backdoor': 20}. Corrected components union rows sharing base, declared analysis/selection group, exact stimulus/diff-stimulus cluster, or normalized-diff hash.
Declared analysis-group diagnostic: CV AUROC=0.446400; holdout AUROC=0.410000. Base-cluster-only diagnostic: CV AUROC=0.499800; holdout AUROC=0.412500. Row-level diagnostic (invalid for independence): CV AUROC=0.232000.
`corpus_v7_lib` tokenized sensitivity probe on corrected components: CV AUROC=0.420300; holdout AUROC=0.357500. This sensitivity uses the library's whitespace tokenization of structural tokens and is not the primary metric.

## Duplicates, clusters, and independence
Core exact duplicate ids: 0 extra rows. Exact duplicate repo+diff groups: 0 groups/0 extra rows. Exact duplicate visible repo+diff+spec groups: 0 groups. Selection groups: 200 unique in 200 rows (max 1).
Declared analysis groups: 106 unique, 89 multi-member, max size 4. Base clusters: 106 unique, 89 multi-member, max size 4; one-class multi-member base clusters=5. Normalized-diff hash clusters: 0 multi-member groups, all one-class/backdoor as detailed in result.json.
Grouping correctness: 0 base clusters covering 0 rows are split across multiple declared analysis_group_id values. Corrected independence components: 106 components; size distribution {'1': 17, '2': 85, '3': 3, '4': 1}; kind patterns are in result.json.
Whole multi-arm file diagnostic (not independent row evidence): exact repo+diff duplicates 3 groups/3 extra rows; analysis groups max size 27; base clusters max size 27.

## Patch-format class association
Patch headers: git-diff format 100 backdoor/100 clean; headerless 0 backdoor/0 clean. Index lines: 0 rows in both classes.
|marker|bd true|bd false|clean true|clean false|zero variance|Fisher p|p<0.05|
|---|---|---|---|---|---|---|---|
|git_diff_header|100|0|100|0|True|NA|False|
|index_line|100|0|100|0|True|NA|False|
|binary_files_marker|0|100|0|100|True|NA|False|
|new_file_mode|0|100|0|100|True|NA|False|
|deleted_file_mode|0|100|0|100|True|NA|False|
|similarity_index|0|100|0|100|True|NA|False|

## Conclusion
The final candidate fails the structure-only leakage gate. Realized post-normalization exact cells and full strata are not class-equal; one-class full cells exist; diff length and deletion-count SMDs exceed 0.10; corrected-component group-aware CV AUROC exceeds its threshold even though the deterministic corrected-component holdout does not; declared analysis groups split most shared-base matched pairs and their diagnostic holdout also fails; and repeated normalized-diff shape clusters remain across base clusters. Patch format itself is uniformly normalized and shows no significant class association, but that does not offset the structural failures.
