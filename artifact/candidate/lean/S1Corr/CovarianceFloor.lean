/-
Track S1 — kernel-verified oversight theorem.
Formulation without Mathlib: finite UNIFORM probability space of N equally-likely
atoms. Probabilities are exact ratios of atom counts — all kernel arithmetic is
Nat, no rational type needed. This exactly matches the finite nature of the
benchmark (deterministic tasks, finite input domains): the measure-theoretic
content is genuinely finite combinatorics.

Theorem targets:
1. COVARIANCE FLOOR / GENERAL PANEL FLOOR: for a panel of k verifiers over N
   atoms, the sum of marginal error counts is bounded by the joint error count
   plus (k-1)·N — the counting Fréchet floor. Proved in full generality by
   induction over the atom list and the panel list (no mathlib).
2. STRICT SEPARATION (WEAKENED — see honest documentation below): a
   kernel-checkable finite-instance family, each instance closed by `decide`.
3. Duplication witness: perfectly-correlated verifiers gain exactly zero.
-/

namespace S1Corr

/-- A verifier error event over a finite uniform space of N atoms. -/
structure Verifier (N : Nat) where
  errs : Fin N → Bool

/-- Count of atoms where the verifier errs. Failure probability is errsCount/N exactly. -/
def errsCount (v : Verifier N) : Nat :=
  (List.finRange N).filter (fun i => v.errs i) |>.length

/-- Count of atoms where ALL verifiers in the panel err simultaneously. -/
def jointErrsCount (panel : List (Verifier N)) : Nat :=
  (List.finRange N).filter (fun i => panel.all (fun v => v.errs i)) |>.length

/-- The duplication witness: a panel of k identical copies of one verifier has
    joint failure count EXACTLY equal to the single verifier's failure count —
    ensembling perfectly-correlated verifiers buys exactly zero. -/
theorem duplicated_panel_joint_eq_single (v : Verifier N) :
    jointErrsCount [v, v] = errsCount v := by
  unfold jointErrsCount errsCount
  congr 1
  apply List.filter_congr
  intro x _
  simp [List.all_cons]

/-- Boolean-to-Nat indicator. -/
def b2n (b : Bool) : Nat := if b then 1 else 0

-- ============================================================
-- GENERAL PANEL FLOOR:  Σ marginals ≤ joint + (k-1)·N
-- ============================================================

/-- Sum of a mapped constant-zero list is zero. -/
theorem sum_map_const_zero (xs : List α) : (xs.map fun _ => 0).sum = 0 := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [List.map, List.sum_cons, ih]

/-- Pointwise-additive maps split sums. -/
theorem sum_map_add (f g : α → Nat) : ∀ xs : List α,
    (xs.map fun x => f x + g x).sum = (xs.map f).sum + (xs.map g).sum := by
  intro xs; induction xs with
  | nil => rfl
  | cons x xs ih => simp [List.map, List.sum_cons, ih]; omega

/-- Filter length is the sum of per-element indicators. -/
theorem filter_length_eq_sum (p : α → Bool) : ∀ xs : List α,
    (xs.filter p).length = (xs.map fun x => b2n (p x)).sum := by
  intro xs; induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases h : p x <;> simp [List.filter, h, b2n, List.sum_cons, ih] <;> omega

/-- Per-atom panel inequality: if c verifiers err at one atom out of a panel of
    length k, then c + 1 ≤ (all-err indicator) + k.  Summed over N atoms this
    yields the panel floor.  Proved by induction over the panel list. -/
theorem per_atom_panel_ineq (x : Fin N) : ∀ panel : List (Verifier N),
    (panel.map fun v => b2n (v.errs x)).sum + 1
      ≤ b2n (panel.all fun v => v.errs x) + panel.length := by
  intro panel; induction panel with
  | nil => simp [b2n]
  | cons v vs ih =>
    cases h1 : v.errs x <;> cases h2 : vs.all (fun v => v.errs x) <;>
      simp [List.map, List.sum_cons, List.all_cons, h1, h2, b2n] at * <;> omega

/-- Master floor inequality over an arbitrary atom list, in indicator-sum form.
    Induction over the atom list; each step is the additive combination of the
    per-atom panel inequality and the induction hypothesis. -/
theorem floor_atoms : ∀ (xs : List (Fin N)) (panel : List (Verifier N)),
    (panel.map fun v => (xs.map fun i => b2n (v.errs i)).sum).sum + xs.length
      ≤ (xs.map fun i => b2n (panel.all fun v => v.errs i)).sum
          + panel.length * xs.length := by
  intro xs; induction xs with
  | nil =>
    intro panel
    simp [List.map, sum_map_const_zero]
  | cons x xs ih =>
    intro panel
    simp only [List.map, List.sum_cons, List.length]
    rw [sum_map_add]
    rw [Nat.mul_succ]
    have hpa := per_atom_panel_ineq x panel
    have hih := ih panel
    omega

/-- GENERAL PANEL FLOOR (additive form): for a panel of k verifiers over N
    uniform atoms, sum of marginal error counts plus N is at most the joint
    error count plus k·N.  Equivalent (for nonempty panels) to the Fréchet form
    Σ marginals ≤ joint + (k-1)·N; see `panel_floor` below. -/
theorem panel_floor_add (panel : List (Verifier N)) :
    (panel.map errsCount).sum + N
      ≤ jointErrsCount panel + panel.length * N := by
  have conv : ∀ v : Verifier N,
      errsCount v = ((List.finRange N).map fun i => b2n (v.errs i)).sum :=
    fun v => filter_length_eq_sum (fun i => v.errs i) (List.finRange N)
  have hconvj : jointErrsCount panel
      = ((List.finRange N).map fun i => b2n (panel.all fun v => v.errs i)).sum :=
    filter_length_eq_sum (fun i => panel.all fun v => v.errs i) (List.finRange N)
  show (panel.map fun v => errsCount v).sum + N ≤ _
  simp only [conv]
  rw [hconvj]
  have h := floor_atoms (List.finRange N) panel
  rw [List.length_finRange] at h
  exact h

/-- GENERAL PANEL FLOOR (mission form): for a nonempty panel of k verifiers over
    N uniform atoms,
      Σ marginal error counts ≤ joint error count + (k-1)·N.
    This is the exact counting content of the Fréchet co-failure floor: the
    marginals alone force at least Σ marginals - (k-1)·N atoms where the whole
    panel co-errs. -/
theorem panel_floor (panel : List (Verifier N)) (hne : panel ≠ []) :
    (panel.map errsCount).sum
      ≤ jointErrsCount panel + (panel.length - 1) * N := by
  have h := panel_floor_add panel
  have hk : 1 ≤ panel.length := by
    cases panel with
    | nil => exact absurd rfl hne
    | cons _ _ => simp [List.length]
  have hmul : (panel.length - 1) * N + N = panel.length * N := by
    have h1 : panel.length - 1 + 1 = panel.length := Nat.sub_add_cancel hk
    calc (panel.length - 1) * N + N
        = (panel.length - 1) * N + 1 * N := by rw [Nat.one_mul]
      _ = (panel.length - 1 + 1) * N := by rw [Nat.add_mul]
      _ = panel.length * N := by rw [h1]
  omega

-- ============================================================
-- STRICT SEPARATION — WEAKENED FINITE-INSTANCE FAMILY
-- ============================================================
/-
HONEST DOCUMENTATION OF THE WEAKENING.

The original target `separation_exists` was universally quantified: for EVERY
verifier v with 0 < errsCount v < N, there exists w with identical marginals
and strictly smaller joint count. The natural proof is the rotation
construction: w errs at atom i+1 exactly where v errs at atom i (shift-by-one
rotation of the atoms). Since rotation is a bijection, marginals are preserved;
since 0 < errs < N the error set cannot be rotation-invariant, so at least one
error atom rotates off the joint — strictly reducing it.

That proof requires finite-set bijection/invariance machinery (a bijection on
Fin N preserves filter counts; a rotation-invariant subset of Fin N is empty or
universal) which is NOT available in core Lean 4 without mathlib, and
rebuilding it from scratch is out of scope for this lane.

We therefore RESTATE the theorem as a kernel-checkable finite-instance family:
for each N ∈ {2,3,4,5,6,7,8} we exhibit the explicit rotation witnesses — v
errs on atoms {0,…,m-1} and w is the shift-by-one rotation erring on atoms
{1,…,m} — and the kernel verifies, by `decide`, that marginals are equal and
the joint count is strictly smaller. The universal statement remains OPEN and
is not claimed anywhere. Every instance below is machine-checked finite
arithmetic; nothing is asserted beyond these instances.
-/

/-- Verifier erring exactly on atoms with val < m (the first m atoms). -/
def errBelow (N m : Nat) : Verifier N := ⟨fun i => i.val < m⟩

/-- Shift-by-one rotation of `errBelow N m`: errs exactly on atoms {1,…,m}
    (atoms whose predecessor errs under errBelow). -/
def errBelowRot (N m : Nat) : Verifier N := ⟨fun i => 1 ≤ i.val ∧ i.val < m + 1⟩

/-- KERNEL-CHECKED SEPARATION INSTANCES: for each N ∈ {2,…,8} with m = 1
    (single-error verifier and its rotation), equal marginals and strictly
    smaller joint — in fact disjoint error sets, joint count 0. -/
theorem separation_instances_single :
    (errsCount (errBelow 2 1) = errsCount (errBelowRot 2 1) ∧
       jointErrsCount [errBelow 2 1, errBelowRot 2 1] < errsCount (errBelow 2 1) ∧
       0 < errsCount (errBelow 2 1) ∧ errsCount (errBelow 2 1) < 2) ∧
    (errsCount (errBelow 3 1) = errsCount (errBelowRot 3 1) ∧
       jointErrsCount [errBelow 3 1, errBelowRot 3 1] < errsCount (errBelow 3 1) ∧
       0 < errsCount (errBelow 3 1) ∧ errsCount (errBelow 3 1) < 3) ∧
    (errsCount (errBelow 4 1) = errsCount (errBelowRot 4 1) ∧
       jointErrsCount [errBelow 4 1, errBelowRot 4 1] < errsCount (errBelow 4 1) ∧
       0 < errsCount (errBelow 4 1) ∧ errsCount (errBelow 4 1) < 4) ∧
    (errsCount (errBelow 5 1) = errsCount (errBelowRot 5 1) ∧
       jointErrsCount [errBelow 5 1, errBelowRot 5 1] < errsCount (errBelow 5 1) ∧
       0 < errsCount (errBelow 5 1) ∧ errsCount (errBelow 5 1) < 5) ∧
    (errsCount (errBelow 6 1) = errsCount (errBelowRot 6 1) ∧
       jointErrsCount [errBelow 6 1, errBelowRot 6 1] < errsCount (errBelow 6 1) ∧
       0 < errsCount (errBelow 6 1) ∧ errsCount (errBelow 6 1) < 6) ∧
    (errsCount (errBelow 7 1) = errsCount (errBelowRot 7 1) ∧
       jointErrsCount [errBelow 7 1, errBelowRot 7 1] < errsCount (errBelow 7 1) ∧
       0 < errsCount (errBelow 7 1) ∧ errsCount (errBelow 7 1) < 7) ∧
    (errsCount (errBelow 8 1) = errsCount (errBelowRot 8 1) ∧
       jointErrsCount [errBelow 8 1, errBelowRot 8 1] < errsCount (errBelow 8 1) ∧
       0 < errsCount (errBelow 8 1) ∧ errsCount (errBelow 8 1) < 8) := by
  decide

/-- KERNEL-CHECKED SEPARATION INSTANCES with NONZERO joint: two-error verifiers
    (m = 2) and their rotations over N ∈ {4,5,6}. Equal marginals 2 = 2; joint
    count is exactly 1 (the overlap atom), strictly less than the marginal 2 —
    independence structure strictly beats correlation structure even when the
    error sets are not disjoint. -/
theorem separation_instances_overlap :
    (errsCount (errBelow 4 2) = errsCount (errBelowRot 4 2) ∧
       jointErrsCount [errBelow 4 2, errBelowRot 4 2] < errsCount (errBelow 4 2) ∧
       0 < jointErrsCount [errBelow 4 2, errBelowRot 4 2] ∧
       0 < errsCount (errBelow 4 2) ∧ errsCount (errBelow 4 2) < 4) ∧
    (errsCount (errBelow 5 2) = errsCount (errBelowRot 5 2) ∧
       jointErrsCount [errBelow 5 2, errBelowRot 5 2] < errsCount (errBelow 5 2) ∧
       0 < jointErrsCount [errBelow 5 2, errBelowRot 5 2] ∧
       0 < errsCount (errBelow 5 2) ∧ errsCount (errBelow 5 2) < 5) ∧
    (errsCount (errBelow 6 2) = errsCount (errBelowRot 6 2) ∧
       jointErrsCount [errBelow 6 2, errBelowRot 6 2] < errsCount (errBelow 6 2) ∧
       0 < jointErrsCount [errBelow 6 2, errBelowRot 6 2] ∧
       0 < errsCount (errBelow 6 2) ∧ errsCount (errBelow 6 2) < 6) := by
  decide

-- Sanity axioms check, evaluated at build time below in CertTest / here.
#print axioms panel_floor
#print axioms panel_floor_add
#print axioms separation_instances_single
#print axioms separation_instances_overlap

end S1Corr
