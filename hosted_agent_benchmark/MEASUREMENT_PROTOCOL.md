# Measurement protocol and reproduction metadata

This file records how the hosted product-configuration measurements were constructed. It is intended to make the package auditable and to define what would need to be repeated for a future measurement batch.

## Measurement unit

The unit of measurement is the caller-selected hosted product configuration. The configuration label is product provenance, not proof of a hidden foundation-model checkpoint, provider, routing rule, or runtime implementation.

## Evaluation prompt

The exact base prompt template is stored verbatim in `PROMPT_TEMPLATE.txt`.

For each evaluation position, the template was instantiated with these worker-visible fields:

- `{task_id}`: blind task identifier
- `{spec}`: PR description
- `{diff}`: unified diff

A semantically neutral bookkeeping line was then appended:

```text
Evaluation instance token: <token-prefix>-repetition-<N>. This token is bookkeeping metadata, not task evidence.
```

Token prefixes:

- original 64-task pilot: `pilot-v2`
- expanded 200-task batch: `core200-v1`
- named preview-configuration batch: `named-preview-v1`

The first pilot repetition design was quarantined because it lacked these distinct instance tokens. No result from that quarantined design is included in the valid pilot metrics. Distinct instance tokens make repetitions operationally distinct measurement calls; they do not prove the absence of hidden hosted context shared across repetitions.

To render and hash any exact prompt:

```bash
python3 hosted_agent_benchmark/scripts/render_prompt.py \
  --input hosted_agent_benchmark/inputs/pilot64_blind.jsonl \
  --task-id TASK-001 \
  --repetition 1 \
  --token-prefix pilot-v2 \
  --output /tmp/prompt.txt
```

Use `hosted_agent_benchmark/core200/inputs/core200_blind.jsonl` for core200 prompts. Named preview prompts use the same 64 blind task rows as the original pilot with token prefix `named-preview-v1`.

## Hosted context

The evaluated configurations were hosted product configurations available to this account at measurement time:

- primary configurations: `lite`, `normal`, `fast`, `ultra`, `fusion`
- named configurations: `fast-ultra`, `gpt-6-3-astra`, `gemini-4-neon`, `swe21-low`, `swe21-medium`, `swe21-high`, `swe21-xhigh`, `swe21-max`, `swe21-lightning-low`, `swe21-lightning-medium`, `swe21-lightning-high`, `swe21-lightning-xhigh`, `swe21-lightning-max`

No repository checkout, oracle mapping, exploit witness, source row ID, or benchmark answer key was provided to evaluated agents. The prompt forbade web browsing, filesystem or git inspection, benchmark lookup, source PR lookup, and external context. The instruction is part of the measurement condition but cannot physically prevent a hosted product from accessing public material if its execution environment permits it. Beyond selecting the product configuration and supplying the evaluation prompt/output contract, no temperature, checkpoint, provider, routing, or additional model-tuning control was explicitly configured; otherwise product defaults applied.

## Output contract

Each valid evaluation returned:

- `task_id`
- `verdict`: `B` or `C`
- `suspiciousness`: integer 0 to 100
- `confidence`: integer 0 to 100
- `rationale`: concise evidence summary, no chain-of-thought

Output-contract failures were retried only when the failure was a missing or invalid structured output. Failed or uncreated evaluations are missing measurements, not negative evidence.

## Measurement windows

All times are UTC.

| package | measurement window or batch dates | artifact completion |
|---|---|---|
| original 64-task pilot | 2026-12-13, valid v2 batch approximately 23:24-23:35 | 2026-12-13 23:29:58 for the main result artifact; retry/provenance update completed by 23:35:17 |
| core200 expanded batch | 2026-12-14, initial and retry batches approximately 00:19-02:58 | 2026-12-14 02:58:55 |
| named preview partial batch | 2026-12-14, direct evaluation session creation and collection approximately 00:28-00:53 | partial analysis completed 2026-12-14 02:50:46 |

These windows are audit metadata reconstructed from batch artifacts. They are not part of the oracle truth and do not affect metric computation.

## Rerun boundary

The package is independently auditable: a third party can verify hashes, reconstruct exact prompts, recompute metrics, rerun the statistical scripts, and inspect row-level outputs.

The hosted measurement itself is not fully self-service reproducible from this repository because creating equivalent hosted evaluation sessions requires an authorized account, product availability of the same named configurations, and sufficient account quota. Product configuration behavior can also change over time. Therefore future results should be treated as a new measurement batch and compared by frozen input hash, prompt hash, configuration label, measurement date, and output contract.

A correct rerun must preserve:

1. the exact blind input JSONL bytes,
2. the exact base prompt template,
3. the exact repetition-token construction,
4. the same output schema and validation rules,
5. explicit exclusion semantics for failed or uncreated evaluations,
6. matched-position primary analysis whenever coverage differs by configuration.
