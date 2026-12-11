import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq : PairCert := { a := 72, b := 38, c := 1, d := 0, n := 111 }

theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq_counts : 72 + 38 + 1 + 0 = 111 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq_frechet_lo : (72 : Nat) ≤ 72 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq_frechet_hi : (72 : Nat) ≤ 73 := by decide
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq_floor_value : max 0 (72 + 38 + (72 + 1) - 111) = 72 := by decide
/-- squared phi exact integer numerator -/
theorem cert_deepseek_coder_6_7b_awq_qwen25_coder_14b_awq_sqphi : ((72*0 - 38*1 : Int)^2) = 1444 := by decide

end S1Corr
