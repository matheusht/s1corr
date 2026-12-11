import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_swe21_x_mistral_7b_instruct_awq : PairCert := { a := 10, b := 0, c := 375, d := 53, n := 438 }

theorem cert_swe21_x_mistral_7b_instruct_awq_counts : 10 + 0 + 375 + 53 = 438 := by decide
theorem cert_swe21_x_mistral_7b_instruct_awq_frechet_lo : (0 : Nat) ≤ 10 := by decide
theorem cert_swe21_x_mistral_7b_instruct_awq_frechet_hi : (10 : Nat) ≤ 10 := by decide
theorem cert_swe21_x_mistral_7b_instruct_awq_floor : max 0 (10 + (385) - 438) = 0 := by decide
theorem cert_swe21_x_mistral_7b_instruct_awq_sqphi : ((10*53 - 0*375 : Int)^2) = 280900 := by decide

end S1Corr
