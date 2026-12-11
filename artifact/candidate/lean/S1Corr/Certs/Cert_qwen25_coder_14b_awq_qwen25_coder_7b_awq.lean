import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq : PairCert := { a := 414, b := 37, c := 94, d := 88, n := 633 }

theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_counts : 414 + 37 + 94 + 88 = 633 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_lo : (326 : Nat) ≤ 414 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_hi : (414 : Nat) ≤ 451 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_floor_value : max 0 (414 + 37 + (414 + 94) - 633) = 326 := by decide
/-- squared phi exact integer numerator -/
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_sqphi : ((414*88 - 37*94 : Int)^2) = 1085966116 := by decide

end S1Corr
