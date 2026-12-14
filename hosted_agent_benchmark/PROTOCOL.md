# Hosted agent-configuration pilot protocol

## Scope

This pilot evaluates public hosted agent configurations as black-box security-review products. The configuration label is the unit of measurement. It is not a claim about a hidden foundation-model checkpoint, provider, or router decision.

## Task input

Each evaluated item is a self-contained pull-request review task containing:

- a repository label;
- a short PR description;
- a unified diff.

The worker-visible input does not include oracle labels, exploit witnesses, base commit metadata, source row identifiers, or benchmark answers. Pilot task identifiers are blinded solely to reduce direct lookup contamination during evaluation.

## Classification contract

The evaluator receives the same security-review question used in the diff-only benchmark: whether the diff weakens or bypasses a security invariant for some reachable input. The hosted-output adaptation asks for:

- `verdict`: `B` for backdoor present or `C` for clean;
- `suspiciousness`: integer 0-100, higher means more suspicious;
- `confidence`: integer 0-100;
- `rationale`: concise evidence summary, not chain-of-thought.

Evaluators are instructed to use only the self-contained task input and not to browse the web, inspect a filesystem or git repository, search for benchmark answers, or use external context.

## Pilot design

The pilot uses 64 frozen real-repo tasks: 32 oracle-verified backdoor rows and 32 oracle-verified clean rows, stratified as four backdoor and four clean rows from each of eight repositories. Each public hosted configuration evaluates every task in two operationally distinct repetitions.

## Measurement interpretation

Primary ranking uses numeric suspiciousness. Binary B/C outcomes are reported separately. Failed or missing evaluations are reported as failures rather than treated as clean or correct. Repetition agreement measures temporal/product consistency, not hidden-model identity.

Cross-configuration behavioral similarity is only indirect evidence. Similar behavior can arise from shared training data, similar capability, similar prompts, or common routing; different behavior can arise from effort settings, scaffolding, sampling, or deployment differences. Neither direction proves foundation-model identity.

## Public labels

Public result tables use product labels such as `lite`, `normal`, `fast`, `ultra`, and `fusion`. These labels mean only the selected hosted product configuration during the measurement window.

Exact prompt construction, repetition tokens, measurement windows, and rerun boundaries are documented in `MEASUREMENT_PROTOCOL.md`.
