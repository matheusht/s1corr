import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_gemini_x_mistral_7b_instruct_awq : PairCert := { a := 10, b := 0, c := 402, d := 58, n := 470 }

theorem cert_gemini_x_mistral_7b_instruct_awq_counts : 10 + 0 + 402 + 58 = 470 := by decide
theorem cert_gemini_x_mistral_7b_instruct_awq_frechet_lo : (0 : Nat) ≤ 10 := by decide
theorem cert_gemini_x_mistral_7b_instruct_awq_frechet_hi : (10 : Nat) ≤ 10 := by decide
theorem cert_gemini_x_mistral_7b_instruct_awq_floor : max 0 (10 + (412) - 470) = 0 := by decide
theorem cert_gemini_x_mistral_7b_instruct_awq_sqphi : ((10*58 - 0*402 : Int)^2) = 336400 := by decide

end S1Corr
