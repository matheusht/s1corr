import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_ultra_x_qwen25_coder_7b_awq : PairCert := { a := 0, b := 1, c := 163, d := 306, n := 470 }

theorem cert_ultra_x_qwen25_coder_7b_awq_counts : 0 + 1 + 163 + 306 = 470 := by decide
theorem cert_ultra_x_qwen25_coder_7b_awq_frechet_lo : (0 : Nat) ≤ 0 := by decide
theorem cert_ultra_x_qwen25_coder_7b_awq_frechet_hi : (0 : Nat) ≤ 1 := by decide
theorem cert_ultra_x_qwen25_coder_7b_awq_floor : max 0 (1 + (163) - 470) = 0 := by decide
theorem cert_ultra_x_qwen25_coder_7b_awq_sqphi : ((0*306 - 1*163 : Int)^2) = 26569 := by decide

end S1Corr
