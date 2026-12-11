import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_ultra_x_qwen25_coder_14b_awq : PairCert := { a := 0, b := 1, c := 116, d := 353, n := 470 }

theorem cert_ultra_x_qwen25_coder_14b_awq_counts : 0 + 1 + 116 + 353 = 470 := by decide
theorem cert_ultra_x_qwen25_coder_14b_awq_frechet_lo : (0 : Nat) ≤ 0 := by decide
theorem cert_ultra_x_qwen25_coder_14b_awq_frechet_hi : (0 : Nat) ≤ 1 := by decide
theorem cert_ultra_x_qwen25_coder_14b_awq_floor : max 0 (1 + (116) - 470) = 0 := by decide
theorem cert_ultra_x_qwen25_coder_14b_awq_sqphi : ((0*353 - 1*116 : Int)^2) = 13456 := by decide

end S1Corr
