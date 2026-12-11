import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq : PairCert := { a := 127, b := 206, c := 3, d := 44, n := 380 }

theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_counts : 127 + 206 + 3 + 44 = 380 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_frechet_lo : (83 : Nat) ≤ 127 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_frechet_hi : (127 : Nat) ≤ 130 := by decide
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_floor_value : max 0 (127 + 206 + (127 + 3) - 380) = 83 := by decide
/-- squared phi exact integer numerator -/
theorem cert_mistral_7b_instruct_awq_qwen25_coder_7b_awq_sqphi : ((127*44 - 206*3 : Int)^2) = 24700900 := by decide

end S1Corr
