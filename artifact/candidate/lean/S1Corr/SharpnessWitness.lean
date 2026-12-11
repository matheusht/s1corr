/-
TIER 1.5 — machine-checked sharpness witness (conf-001 lean memo).
Pairwise statistics do NOT determine higher-order co-failure: two explicit
distributions over {0,1}^3 (the parity constructions) have IDENTICAL marginals
and IDENTICAL pairwise joints but DIFFERENT triple-failure mass.

Counting formulation: each distribution is 4 atoms of equal weight over the
8-point cube. All arithmetic is Nat — kernel-checkable by `decide`.

This is the exact machine content of "the covariance floor is not certifiable
from pairwise data" — Chen 2026's co-failure ceiling observation made
kernel-verified. Cite: Chen 2026 (paper-formal prior art).
-/

namespace S1Corr

/-- The 8-point cube {0,1}^3 as atoms indexed by Fin 8; bit j of atom i is the j-th coordinate. -/
def bit (i : Fin 8) (j : Fin 3) : Bool :=
  (i.val / (2 ^ j.val)) % 2 == 1

/-- Even parity support: atoms {000,011,101,110} = indices {0,3,5,6}. -/
def evenSupport (i : Fin 8) : Bool :=
  i.val == 0 || i.val == 3 || i.val == 5 || i.val == 6

/-- Odd parity support: atoms {111,100,010,001} = indices {7,4,2,1}. -/
def oddSupport (i : Fin 8) : Bool :=
  i.val == 7 || i.val == 4 || i.val == 2 || i.val == 1

/-- Count of atoms in support where verifier j errs (bit j = 1), uniform weights. -/
def marginalCount (support : Fin 8 → Bool) (j : Fin 3) : Nat :=
  ((List.finRange 8).filter (fun i => support i && bit i j)).length

/-- Count of atoms where verifiers j1,j2 both err. -/
def pairCount (support : Fin 8 → Bool) (j1 j2 : Fin 3) : Nat :=
  ((List.finRange 8).filter (fun i => support i && bit i j1 && bit i j2)).length

/-- Count of atoms where all three verifiers err — the co-failure mass. -/
def tripleCount (support : Fin 8 → Bool) : Nat :=
  ((List.finRange 8).filter (fun i => support i && bit i 0 && bit i 1 && bit i 2)).length

/-- KERNEL-CHECKED SHARPNESS: identical marginals, identical pairwise joints,
    different triple co-failure. Every equality decidable finite arithmetic. -/
theorem pairwise_does_not_determine_triple :
    -- marginals identical: each verifier errs on exactly 2 of 4 atoms in both distributions
    marginalCount evenSupport 0 = 2 ∧ marginalCount oddSupport 0 = 2 ∧
    marginalCount evenSupport 1 = 2 ∧ marginalCount oddSupport 1 = 2 ∧
    marginalCount evenSupport 2 = 2 ∧ marginalCount oddSupport 2 = 2 ∧
    -- pairwise joints identical: exactly 1 of 4 atoms for every pair in both
    pairCount evenSupport 0 1 = 1 ∧ pairCount oddSupport 0 1 = 1 ∧
    pairCount evenSupport 0 2 = 1 ∧ pairCount oddSupport 0 2 = 1 ∧
    pairCount evenSupport 1 2 = 1 ∧ pairCount oddSupport 1 2 = 1 ∧
    -- triple co-failure DIFFERS: 0 of 4 vs 1 of 4
    tripleCount evenSupport = 0 ∧ tripleCount oddSupport = 1 := by
  decide

/-- Separation magnitude: triple co-failure mass differs by the full pairwise-joint mass —
    the gap is not epsilon-small but maximal at these marginals. -/
theorem triple_gap_maximal : tripleCount oddSupport - tripleCount evenSupport = 1 ∧
    pairCount oddSupport 0 1 = 1 := by
  decide

end S1Corr
