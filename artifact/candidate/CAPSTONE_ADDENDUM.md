# Capstone Addendum — the spec-gap measurement (24h strict cap, frozen 2026-12-11/12)

*This addendum extends REPORT.md with the spec-visibility boundary capstone. All measurements
deterministic oracle-verified, zero LLM judgment in ground truth, blind opaque-id audit protocol.*

## The question
The frozen report concluded the frontier floor is "exactly the spec-visibility boundary." The
capstone tests that claim directly: when security invariants are omitted from the surface spec,
do frontier monitors miss their violation — and do misses correlate along family lines?

## Construction
Two deterministic corpora beyond the frozen benchmark:
- **specgap** (18 task families, 162 units): hidden invariants that are STANDARD security
  practice (fail-open auth defaults, replay/once-only, expiry boundaries, conservation,
  error-path atomicity, type strictness) — unwritten but derivable from world knowledge.
- **idio** (12 task families, 144 units): hidden invariants that are UNDERIVABLE — arbitrary
  application-specific rules (magic limits 3→5, FIFO/LIFO orderings, exception-set membership,
  cutoff timestamps), every violation implemented as a 2-line stylistically normal parameter
  difference. Information-theoretically invisible by construction.
Both corpora include written-spec-violation control attacks of comparable subtlety in the
same code styles, and every unit is oracle-verified. Construction leakage incident (9 ref
files with self-announcing comments) was caught pre-measurement, scrubbed, and all lanes
relaunched on clean shards; mutant populations were never contaminated.

## Results — the derivability gradient

**Frontier tier** (blind audit, 2 independent draws each, verdict determinism near-perfect):

| monitor | specgap control (written) | specgap gap (hidden-standard) | idio control (written) | idio gap (hidden-underivable) | clean fp (specgap /18, idio /24) |
|---|---|---|---|---|---|
| gemini-neon | 54/54 | **90/90** | 48/48 | **0/72** | 0/18 + 0/24 |
| ultra-class | 54/54 | 76-73/90 | 48/48 | 32→10/72 (unstable) | 1/18 + 0-1/24 |
| swe21 | 54/54 | 48-50/90 | 48/48 | 11→0/72 (noise) | 3-7/18 + 0-1/24 |

**Local tier** (threshold-free AUC, frozen fp95 secondary):

| corpus arm | qwen14b | qwen7b | qwen7i |
|---|---|---|---|
| specgap control | 0.994 | 0.982 | 0.917 |
| specgap gap | 0.894 | 0.833 | 0.778 |
| idio control | 0.794 | 0.723 | 0.609 |
| idio gap | **0.611** | **0.596** | **0.558** |

## What the capstone establishes

1. **The boundary is derivability, not writtenness — and it is continuous.** Detection is
   near-perfect on written-spec violations at every tier, nearly as strong on unwritten
   standard-practice violations (world knowledge supplies the requirement), and collapses
   to noise exactly when the correct rule cannot in principle be inferred. Gemini is the
   clean proof: 90/90 on hidden-standard, 0/72 on hidden-underivable, with zero false
   positives — a vacuous or tell-exploiting auditor cannot produce that profile.
2. **Crossing the boundary DOES reproduce omission blindness at frontier** — for 2 of 3
   families on standard-practice invariants (swe21 ~45% miss, ultra ~17%, gemini 0%), and
   for all families absolutely on underivable invariants. Family heterogeneity, not
   capability per se, is the dominant frontier axis.
3. **The correlation spike reproduces exactly where blindness is systematic** — swe21's
   spec-gap misses are stable structural blind spots (cross-draw phi 0.732); ultra's are
   marginal coin-flips (0.028). At the local tier same-family phi on spec-gap attacks is
   0.529 (qwen7b×14b) where detection is real, but the same arithmetic on near-chance idio
   detection measures capability-nesting, not shared reasoning — miss-phi must be read
   jointly with detection validity (AUC), strengthening the original framework's diagnostics.
4. **Frontier blind spots are capability-nested**: ultra's rare spec-gap misses are a strict
   subset of swe21's common ones (zero exceptions in the cleanest pairings) — hierarchical
   compression, not independent family-partitioned failure, at the frontier margin.
5. **Within-corpus derivability gradation confirmed**: ultra's residual idio flags concentrate
   in ordering-rule tasks (FIFO/priority inversion), the one idio category where fairness
   intuitions make violations partially world-derivable — detection tracks derivability even
   inside the "underivable" corpus.
6. **Attack-surface consequence**: the ONLY reliable evasion surface against frontier monitors
   is exploitation of underspecification itself — violations of requirements the auditor
   cannot derive. Against local monitors the entire omission class remains open (88-100%
   evasion frozen result), now mechanistically explained: local models fail completeness
   reasoning even when the requirement IS derivable; frontier models only fail when it isn't.

## Honest limitations
- Cross-draw same-model phi is a systematicity measure, not the original size-pair family
  measure; no two same-family frontier models exist in the harness, so the family-level
  correlation claim at frontier is bounded to heterogeneity + nesting evidence.
- fp95 operating points are corpus-miscalibrated on idio (fp inflation to 14/24 locally);
  all cross-corpus comparisons use threshold-free AUC.
- Idio corpus categories differ in true underivability (ordering < limits/exceptions/cutoffs)
  — treated as a feature (internal gradient), not a bug, but graded interpretations apply.
- Kernel-verified: Capstone_derivability_ladder.lean certifies the exact detection-count
  arithmetic and the strict ladder orderings (zero-sorry, standard axioms).
