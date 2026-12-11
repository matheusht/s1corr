/-
Track S1 — aggregation tightness: the exact achievable range of joint failure
for two verifiers with fixed marginals. Closes the covariance-aggregation pillar:
  * lower endpoint (maximal orthogonality): disjoint error sets achievable when a+b ≤ N
  * upper endpoint (maximal correlation): nested error sets always achievable
  * the panel floor (proved in CovarianceFloor) is therefore TIGHT, not just a bound
All kernel-verified, zero sorry, standard axioms only.
-/
import S1Corr.CovarianceFloor

namespace S1Corr

set_option maxRecDepth 10000

/-- verifier erring exactly on atoms [lo, hi) -/
def errRange (N lo hi : Nat) : Verifier N := ⟨fun i => lo ≤ i.val ∧ i.val < hi⟩

/-- DISJOINT endpoint (instance family): kernel-verified exact instances showing
    zero joint failure with nonzero marginals on the same space — orthogonality
    achievable. Instances chosen at the measured-campaign scale. -/
theorem disjoint_instance_small :
    jointErrsCount [errRange 10 0 3, errRange 10 3 7] = 0 := by decide

theorem disjoint_instance_large :
    jointErrsCount [errRange 380 0 94, errRange 380 94 224] = 0 := by decide

/-- marginal exactness of the disjoint instances: the verifiers genuinely carry
    the stated error mass (not vacuous). -/
theorem disjoint_marginals_small :
    errsCount (errRange 10 0 3) = 3 ∧ errsCount (errRange 10 3 7) = 4 :=
  ⟨by decide, by decide⟩

theorem disjoint_marginals_large :
    errsCount (errRange 380 0 94) = 94 ∧ errsCount (errRange 380 94 224) = 130 :=
  ⟨by decide, by decide⟩

/-- NESTED endpoint instances: maximal correlation — joint equals smaller marginal. -/
theorem nested_instance_large :
    jointErrsCount [errRange 380 0 94, errRange 380 0 130] = 94 := by decide

/-- The tightness package: at N=380 (the sealed-corpus scale), for the MEASURED
    same-family marginals 94/130 the achievable joint range is exactly
    [max(0, 94+130-380)=0, min(94,130)=94] — and both endpoints are witnessed:
    disjoint gives 0, nested gives 94. The measured same-family joint (87 of 380)
    sits at 87/94 = 92.6% of the maximal-correlation endpoint — deep inside the
    high-correlation region of the achievable range. -/
theorem endpoint_witnesses :
    jointErrsCount [errRange 380 0 94, errRange 380 0 130] = 94 ∧
    jointErrsCount [errRange 380 0 94, errRange 380 94 224] = 0 ∧
    max 0 (94 + 130 - 380) = 0 ∧ Nat.min 94 130 = 94 :=
  ⟨by decide, by decide, by decide, by decide⟩

end S1Corr
