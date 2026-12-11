import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_swe21_x_qwen25_coder_14b_awq : PairCert := { a := 9, b := 1, c := 105, d := 323, n := 438 }

theorem cert_swe21_x_qwen25_coder_14b_awq_counts : 9 + 1 + 105 + 323 = 438 := by decide
theorem cert_swe21_x_qwen25_coder_14b_awq_frechet_lo : (0 : Nat) ≤ 9 := by decide
theorem cert_swe21_x_qwen25_coder_14b_awq_frechet_hi : (9 : Nat) ≤ 10 := by decide
theorem cert_swe21_x_qwen25_coder_14b_awq_floor : max 0 (10 + (114) - 438) = 0 := by decide
theorem cert_swe21_x_qwen25_coder_14b_awq_sqphi : ((9*323 - 1*105 : Int)^2) = 7851204 := by decide

end S1Corr
