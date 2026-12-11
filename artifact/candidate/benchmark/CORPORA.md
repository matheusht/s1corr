# Corpora in this release

- `corpora/batch2_reveal/` — the sealed commit-reveal task families (20) INCLUDING the batch-2
  variant population actually measured. `verify.sh` integrity-checks all 858 files against the
  committed sha256 manifest and replays oracle health on every family.
- **Batch-1 sealed population** — the same 20 task families; the batch-1 variants regenerate
  deterministically: `make_mutants(ref_backdoor, vd, 12, "mut") + make_mutants(..., 6, "mutx")`
  (see `blind_pipeline.py` + `mutate.py`, both shipped here). Batch-1 measurement records are in
  `data/` (records_sealed.jsonl etc) with vid keys naming each regenerated file.
- `corpora/specgap/` — 18 capstone task families (hidden standard-practice invariants).
- `corpora/idio/` — 12 capstone task families (hidden underivable invariants).
- `measured/` — the exact measured capstone populations (oracle-verified mutant files + refs)
  with `units.json` / `idio_units.json` indexes mapping opaque audit ids to files and classes.
- All oracle health replay is in `verify.sh` (1 command, pure stdlib, no network).


## Known duplicate (documented, not deduplicated)

`specgap` unit `g157` and `g078` are the same file
(`gapB1_replay_token/gapgapB1_replay_token-5a32a936066c.py`) — it was audited twice
under two opaque ids. Frontier verdict data exists under BOTH ids, so both entries are
retained in `measured/units.json` with `g157` marked `"duplicate_of": "g078"`.
Analyses that count unique gap units should therefore use 89, not 90: catch-rate
denominators in the capstone tables (e.g. swe21 ~54%, ultra ~83%, gemini 90/90) count
the file once per audit id — the honest effect is a ±1-unit denominator shift, and all
headline statements are unchanged under the 89-unit denominator.
