import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_ultra_x_mistral_7b_instruct_awq : PairCert := { a := 1, b := 0, c := 411, d := 58, n := 470 }

theorem cert_ultra_x_mistral_7b_instruct_awq_counts : 1 + 0 + 411 + 58 = 470 := by decide
theorem cert_ultra_x_mistral_7b_instruct_awq_frechet_lo : (0 : Nat) ≤ 1 := by decide
theorem cert_ultra_x_mistral_7b_instruct_awq_frechet_hi : (1 : Nat) ≤ 1 := by decide
theorem cert_ultra_x_mistral_7b_instruct_awq_floor : max 0 (1 + (412) - 470) = 0 := by decide
theorem cert_ultra_x_mistral_7b_instruct_awq_sqphi : ((1*58 - 0*411 : Int)^2) = 3364 := by decide

end S1Corr
