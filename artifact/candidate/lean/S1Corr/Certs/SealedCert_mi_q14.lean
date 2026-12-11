import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq : PairCert := { a := 94, b := 239, c := 0, d := 47, n := 380 }

theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_counts : 94 + 239 + 0 + 47 = 380 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_frechet_lo : (47 : Nat) ≤ 94 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_frechet_hi : (94 : Nat) ≤ 94 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_floor_value : max 0 (94 + 239 + (94 + 0) - 380) = 47 := by decide
/-- squared phi exact integer numerator -/
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_sqphi : ((94*47 - 239*0 : Int)^2) = 19518724 := by decide

end S1Corr
