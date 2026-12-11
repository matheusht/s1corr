import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq : PairCert := { a := 89, b := 21, c := 1, d := 0, n := 111 }

theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq_counts : 89 + 21 + 1 + 0 = 111 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq_frechet_lo : (89 : Nat) ≤ 89 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq_frechet_hi : (89 : Nat) ≤ 90 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq_floor_value : max 0 (89 + 21 + (89 + 1) - 111) = 89 := by decide
/-- squared phi exact integer numerator -/
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_7b_awq_sqphi : ((89*0 - 21*1 : Int)^2) = 441 := by decide

end S1Corr
