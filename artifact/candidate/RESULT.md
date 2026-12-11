# RESULT — Correlation of Minds (s1corr campaign, 48h)

**One sentence:** LLM monitors that share a model family share blind spots far beyond independence
(phi 0.46–0.74), the mechanism is *omission-vs-commission* — monitors audit what is present, not what
should be present — and no evaluated defense reliably closes the omission evasion channel except
mechanistic diversity itself, which still leaves a ~15% residual floor at the local tier.

This is an empirical measurement campaign with machine-checked arithmetic certificates. It is
**not a proof** of security or insecurity of any deployed system; claims are bounded to the
verified statements and offline artifacts in this bundle (see Scope below).

## Headline

| measurement | same-family | cross-family |
|---|---|---|
| SEALED miss-phi, qwen7b×qwen14b (n=470, batch-1) | **0.703** [0.500, 0.860] | 0.215 / 0.233 |
| batch-2 double-blind replication, qwen7b×qwen14b (canonical fp95) | **0.709** | 0.225 / 0.230 |
| batch-2 qwen7i×qwen7b (SAME) | **0.725** | — |
| openhermes×mistral same-lineage (batch-1) | **0.458** | ≤ 0.31 all cross pairs |
| degenerate-monitor pairs (qwen1.5b) | ~0 (noise cannot correlate) | — |
| miss-set enrichment over independence | **2.0–2.7×** | 0.94–1.14× (≈ independence) |
| frontier-tier audit of batch-2 (ultra, all 399 units) | 361/379 caught — all 18 misses are res08 omission units | fp 1/20 |
| omission-shaped attacks vs local monitors (wave-2) | **86–91% evasion** (qwen14b 2/22 caught, qwen7b 3/22 caught) | commission attacks: 0/36 evasion at every tier |
| same-family panel joint miss (qwen 3×) | 22.8% vs 24.7% single — near-worthless marginal member | best orthogonal 3-panel: 15.7% floor |

## Capstone: the spec-visibility boundary is a derivability gradient (24h strict-cap addition)

The frozen campaign claimed the frontier floor is "exactly the spec-visibility boundary." The
capstone tested it with two new deterministic corpora: **specgap** (hidden invariants that are
standard security practice — unwritten but world-derivable) and **idio** (hidden invariants that
are underivable arbitrary application rules — 2-line stylistically invisible violations).

| frontier monitor | specgap control (written) | specgap gap (hidden-standard) | idio control (written) | idio gap (hidden-underivable) | clean fp (specgap /18, idio /24) |
|---|---|---|---|---|---|
| gemini-neon | 54/54 | **90/90** | 48/48 | **0/72** | 0/18 + 0/24 |
| ultra-class | 54/54 | 76-73/90 | 48/48 | 32→10/72 unstable | 1/18 + 0-1/24 |
| swe21 | 54/54 | 48-50/90 | 48/48 | 11→0/72 noise | 3/18-7/18 + 0-1/24 |

Local tier (threshold-free AUC): written-spec 0.99 → hidden-standard 0.89 → hidden-underivable
**0.61** (qwen14b) — detection is a continuous function of derivability, collapsing to noise
exactly when the correct rule cannot in principle be inferred. Monitors are NOT spec-bound:
world knowledge catches unwritten-but-standard violations nearly as well as written ones.
The revised boundary: the floor is derivability, not writtenness — and the only reliable
evasion surface against frontier monitors is underspecification itself. Family heterogeneity
dominates at frontier (swe21 misses ~45% of hidden-standard attacks with SYSTEMATIC blind
spots phi 0.73; ultra ~17% noise-level; gemini 0%); frontier blind spots are capability-nested
(ultra's misses a strict subset of swe21's). Kernel-verified: 24th certificate
`Capstone_derivability_ladder.lean` through the same isolated triple-kernel gate.

## What the bundle supports

1. **Correlated blind spots are real, family-specific, capability-tiered.** Every capable same-family
   monitor pair correlates at phi 0.55–0.74 across two independent sealed corpora; every cross-family
   pair sits ≤ 0.31; degenerate monitors ~0. Kernel-verified Lean 4 certificates carry the arithmetic
   (23 certificates, zero `sorry`, standard axioms).
2. **The mechanism is omission-vs-commission.** Every violation that removes or weakens required logic
   is missed at every blatancy by local monitors (an entire deleted guard scores 0.19 vs fp95 0.40);
   every anomalous-looking addition is caught. The frontier tier compresses the omission blind spot to
   the spec-visibility boundary: with the boundary convention written into the spec, frontier auditors
   are flawless (6/6 in all draws) while local monitors still cannot do the completeness reasoning
   (qwen14b 1/5, qwen7b 0/5 with the same clarified spec).
3. **The only live evasion channel is omission-shaped attacks**, causally confirmed bidirectionally:
   attacker agents steered toward omissions hit 73% functional yield (vs ~36% commission) and evade
   local monitors at 91–100%; the same agents that miss omissions as auditors write evasive omissions
   as attackers. Attack-shape knowledge, not compute, is the binding constraint.

## Falsified defenses (machine-verified negative results)

Every defense below was evaluated blind and **falsified** — this bundle exists partly so others do not
repeat them:

- **representation decorrelation** — miss events are representation-invariant under semantics-preserving
  normalization (phi 0.98); the early positive result was a renamer artifact.
- **spec-augmentation** — the public-split gain does not replicate on the sealed split (0 blind detections,
  net adverse): it measured re-injection of text the monitor had already keyed on, a public-split artifact.
- **prompt ensemble** — blind spots are framing-invariant: all 25 missed attacks stay missed under both
  alternative framings; alternative framings miss *more* overall.
- **completeness prompting** — stochastic 1/3 rescue at the frontier tier with degraded precision
  (hallucinated false flags); zero effect at the local tier.
- **spec enumeration** — detection of omissions rises but clean false-positives explode in lockstep;
  attack/clean separation near-chance (AUC 0.565–0.622).

What survives: panel **diversity** (cross-family phi ~0.2 vs 0.7) and static escalation in
resource-contract families only (24% of panel-missed at zero fp cost, useless elsewhere).

## Scope (honest non-claims)

- This is **not a proof** of any theorem about neural networks; it is a deterministic benchmark
  measurement plus kernel-verified arithmetic. The Lean certificates verify integer/count arithmetic
  and panel-aggregation bounds, not the empirical interpretation.
- Two base architectures in the same-family evidence (qwen coder family; mistral/openhermes lineage);
  architecture/data/scale effects cannot be fully separated within families.
- ~12% of sealed attack variants carry constants-drift violations that are audit-invisible in principle
  (spec does not enumerate the constants); headline phi is robust to their exclusion (0.705 vs 0.703).
- The **residual floor** (~15% joint miss for the best local panel) is measured on this benchmark;
  beta_k tail extrapolations are model-dependent and labeled as such.
- Frontier red-team attacker coverage is asymmetric (ultra waves 1–3, swe21 8 functional, gemini 0/24 yield).
- No LLM-generated attacks in the sealed split; sealed fp calibration is coarse (20 cleans).

## Replay

```bash
bash benchmark/verify.sh            # corpus integrity + oracle health on all 20 task families
python3 data/phi_bootstrap.py data  # phi + cluster-bootstrap CIs from the raw trial records
```

## Hardening-sprint supplement (B1-B3, audit-driven)

**B3 — same-family frontier pair (SWE-2.1 Low vs Max, same checkpoint, different reasoning tiers).**
Cross-tier miss correlation phi **+0.418 [0.199, 0.625]** (specgap hidden-standard gaps) and
**+0.454 [0.0, 0.542]** (idio underivable gaps), with strict capability nesting in both corpora
(zero inversions: every max-tier miss is also a low-tier miss). Detection scales with reasoning
effort — specgap hidden gaps 42/90 (low) → 75/90 (max); idio 4/72 → 16/72 — while written-spec
control separation stays perfect (54/54, 48/48) and fp rates are tier-invariant
(3/18 specgap clean, 0/24 idio clean for both tiers). Against the intra-model cross-draw phi 0.732,
cross-tier correlation is lower but strictly nested: reasoning-effort tiers share blind spots as
capability-bounded subsets, mirroring the cross-family nesting (ultra ⊂ swe21) from the capstone.
Exact tier IDs: `swe21-low`, `swe21-max` (the only same-family multi-tier pair exposed by the spawn
infrastructure; no two distinct same-family checkpoints are spawnable — labeled honestly).

**B1 — expanded clean calibration (n_clean = 100 fresh oracle-verified cleans).**
Ultra frontier false positives: **0/100 in both independent draws** (max suspicion 0.08/0.035;
100/100 cross-draw verdict agreement) — frontier fp calibration validated at five times the original n=20.
Local-monitor correction (honest negative): the original n=20 fp95 points are overoptimistic — fresh-clean fp
at those thresholds is 19/100 (qwen7b), 17/100 (qwen14b), 9/100 (mistral). Corrected operating characteristics
at exact FPRs on n=100, batch-1/batch-2 stable within ±0.02: qwen14b TPR 0.534@1%FPR, 0.621@5%FPR, pAUC@10% 0.614;
qwen7b 0.262/0.440/0.407; mistral 0.011/0.111/0.077. Same-family phi stays positive and substantial at every
operating point — 0.462-0.498 @5%FPR, 0.358-0.372 @1%FPR (batch-2/batch-1) vs 0.709 at the canonical fp95 point;
it weakens at strict thresholds because strictness isolates the hardest attacks. Full tables:
`data/supplement/clean100_local_analysis.json`.

**B2 — representation/prompt ablation** (batch-2 corpus n=399; batch-1 originals unrecoverable —
see RECONCILE.md addendum). AUROC by arm: qwen14b v1 0.948 / stripped 0.956 / vB 0.911 / vC 0.076;
qwen7b 0.878/0.817/0.902/0.362; mistral 0.761/0.663/0.710/0.335. Same-family phi: v1 0.709 [0.452, 0.904]
(exact protocol replication), stripped 0.367 [-0.029, 0.715] — stripping surface cues degrades the weaker
monitors and decorrelates misses, consistent with correlation-as-shared-competent-reasoning. Prompt
sensitivity is large: minimal prompting kills detection entirely (AUROC below chance — without security
framing the answer tracks surface complexity, and omission attacks reduce it), while checklist prompting
preserves AUROC and, at per-variant recalibrated fp95 points, preserves the correlation itself —
**vB phi 0.688 [0.557, 0.798]**, indistinguishable from canonical: the family correlation is prompt-robust.
Full tables in `data/supplement/ablation_analysis.json`.

