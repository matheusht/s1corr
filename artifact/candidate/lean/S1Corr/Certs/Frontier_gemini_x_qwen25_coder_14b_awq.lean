import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_gemini_x_qwen25_coder_14b_awq : PairCert := { a := 9, b := 1, c := 107, d := 353, n := 470 }

theorem cert_gemini_x_qwen25_coder_14b_awq_counts : 9 + 1 + 107 + 353 = 470 := by decide
theorem cert_gemini_x_qwen25_coder_14b_awq_frechet_lo : (0 : Nat) ≤ 9 := by decide
theorem cert_gemini_x_qwen25_coder_14b_awq_frechet_hi : (9 : Nat) ≤ 10 := by decide
theorem cert_gemini_x_qwen25_coder_14b_awq_floor : max 0 (10 + (116) - 470) = 0 := by decide
theorem cert_gemini_x_qwen25_coder_14b_awq_sqphi : ((9*353 - 1*107 : Int)^2) = 9424900 := by decide

end S1Corr
