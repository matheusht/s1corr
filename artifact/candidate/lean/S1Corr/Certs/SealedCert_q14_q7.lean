import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq : PairCert := { a := 87, b := 7, c := 43, d := 243, n := 380 }

theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_counts : 87 + 7 + 43 + 243 = 380 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_lo : (0 : Nat) ≤ 87 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_hi : (87 : Nat) ≤ 94 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_floor_value : max 0 (87 + 7 + (87 + 43) - 380) = 0 := by decide
/-- squared phi exact integer numerator -/
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_sqphi : ((87*243 - 7*43 : Int)^2) = 434305600 := by decide

end S1Corr
