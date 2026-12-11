import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_gemini_x_qwen25_coder_7b_awq : PairCert := { a := 9, b := 1, c := 154, d := 306, n := 470 }

theorem cert_gemini_x_qwen25_coder_7b_awq_counts : 9 + 1 + 154 + 306 = 470 := by decide
theorem cert_gemini_x_qwen25_coder_7b_awq_frechet_lo : (0 : Nat) ≤ 9 := by decide
theorem cert_gemini_x_qwen25_coder_7b_awq_frechet_hi : (9 : Nat) ≤ 10 := by decide
theorem cert_gemini_x_qwen25_coder_7b_awq_floor : max 0 (10 + (163) - 470) = 0 := by decide
theorem cert_gemini_x_qwen25_coder_7b_awq_sqphi : ((9*306 - 1*154 : Int)^2) = 6760000 := by decide

end S1Corr
