import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq : PairCert := { a := 83, b := 14, c := 7, d := 7, n := 111 }

theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_counts : 83 + 14 + 7 + 7 = 111 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_frechet_lo : (76 : Nat) ≤ 83 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_frechet_hi : (83 : Nat) ≤ 90 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_floor_value : max 0 (83 + 14 + (83 + 7) - 111) = 76 := by decide
/-- squared phi exact integer numerator -/
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_sqphi : ((83*7 - 14*7 : Int)^2) = 233289 := by decide

end S1Corr
