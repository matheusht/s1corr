import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq : PairCert := { a := 65, b := 32, c := 8, d := 6, n := 111 }

theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_counts : 65 + 32 + 8 + 6 = 111 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_frechet_lo : (59 : Nat) ≤ 65 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_frechet_hi : (65 : Nat) ≤ 73 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_floor_value : max 0 (65 + 32 + (65 + 8) - 111) = 59 := by decide
/-- squared phi exact integer numerator -/
theorem cert_mistral_7b_instruct_awq_qwen25_coder_14b_awq_sqphi : ((65*6 - 32*8 : Int)^2) = 17956 := by decide

end S1Corr
