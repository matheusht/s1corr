import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq : PairCert := { a := 418, b := 38, c := 96, d := 191, n := 743 }

theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_counts : 418 + 38 + 96 + 191 = 743 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_lo : (227 : Nat) ≤ 418 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_frechet_hi : (418 : Nat) ≤ 456 := by decide
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_floor_value : max 0 (418 + 38 + (418 + 96) - 743) = 227 := by decide
/-- squared phi exact integer numerator -/
theorem cert_qwen25_coder_14b_awq_qwen25_coder_7b_awq_sqphi : ((418*191 - 38*96 : Int)^2) = 5804916100 := by decide

end S1Corr
