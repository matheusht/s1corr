import S1Corr.CertChecker
/- auto-generated measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq : PairCert := { a := 97, b := 13, c := 0, d := 1, n := 111 }

theorem cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq_counts : 97 + 13 + 0 + 1 = 111 := by decide
theorem cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq_frechet_lo : (96 : Nat) ≤ 97 := by decide
theorem cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq_frechet_hi : (97 : Nat) ≤ 97 := by decide
theorem cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq_floor_value : max 0 (97 + 13 + (97 + 0) - 111) = 96 := by decide
/-- squared phi exact integer numerator -/
theorem cert_deepseek_coder_6_7b_awq_mistral_7b_instruct_awq_sqphi : ((97*1 - 13*0 : Int)^2) = 9409 := by decide

end S1Corr
