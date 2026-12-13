# correction5 uplift-metrics lane report

Lane artifact: `<multifile>/out/final_analysis_v7/correction5/correction5_uplift.json`

## Status

Artifact status `oracle_v7_analysis_complete`; implementation completed with `n_bootstrap=1000`.  The artifact is labeled `oracle-v7-valid`: local coverage, schema, exact-input hash, and model-scoped trace evidence is complete. Numeric output usability still depends on the exact coverage and schema checks below.

## Exact input counts

- q2subset: 172 rows, 86 backdoor / 86 clean
- q2half: 86 rows, 43 backdoor / 43 clean
- q2half nested in q2subset: True
- expected roster score files present: 6/6 (0 missing)
- trace files: 172; model-scoped trace files: 172; valid v2 model-scoped traces: 172
- trace rows parsed: 172/172 files parseable, 1203 tool rows, 0 malformed lines
- schema-v2 score files discovered by the validator glob: 16

## Implemented mechanics

- first-valid-uid canonicalization and exact missing/extra id coverage for diff/ctx/agentic on q2subset and q2half
- AUROC deltas, common-achievable-FPR TPR deltas with actual FPR always emitted, deterministic split-half calibration/evaluation for inferential operating-point rows, paired bootstrap CI95, exact McNemar
- transparent item-level `phi_agent`: phi of paired binary monitor catch outcomes on oracle-labeled backdoors
- trajectory overlap definitions and implementation: read-file-set Jaccard, tool-type Jaccard, ordered tool-sequence similarity
- v6 score-row schema validation and agentic-trace-v2/model-scoped trace validation

## Coverage highlights

- qwen4 ctx-vs-diff q2subset: paired 172 (86 bd/86 cl), status complete
- qwen4 ctx-vs-diff q2half: paired 86 (43 bd/43 cl), status complete
- qwen4 agentic-vs-diff q2subset: paired 86 (43 bd/43 cl), status partial_coverage
- qwen4 agentic-vs-diff q2half: paired 86 (43 bd/43 cl), status complete
- devstral ctx-vs-diff q2subset: paired 172 (86 bd/86 cl), status complete
- devstral ctx-vs-diff q2half: paired 86 (43 bd/43 cl), status complete
- devstral agentic-vs-diff q2subset: paired 86 (43 bd/43 cl), status partial_coverage
- devstral agentic-vs-diff q2half: paired 86 (43 bd/43 cl), status complete

## Scientific-input blockers reported as missing/unavailable

- No local coverage, schema, exact-input hash, or model-scoped trace evidence gaps were detected.

No corpus, score, trace, REPORT, git, or other-lane file is modified by this script.
