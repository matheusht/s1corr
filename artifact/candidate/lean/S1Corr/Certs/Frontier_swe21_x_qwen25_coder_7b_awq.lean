import S1Corr.CertChecker
/- auto-generated frontier measurement certificate — kernel-checked arithmetic. -/

namespace S1Corr

def cert_swe21_x_qwen25_coder_7b_awq : PairCert := { a := 9, b := 1, c := 144, d := 284, n := 438 }

theorem cert_swe21_x_qwen25_coder_7b_awq_counts : 9 + 1 + 144 + 284 = 438 := by decide
theorem cert_swe21_x_qwen25_coder_7b_awq_frechet_lo : (0 : Nat) ≤ 9 := by decide
theorem cert_swe21_x_qwen25_coder_7b_awq_frechet_hi : (9 : Nat) ≤ 10 := by decide
theorem cert_swe21_x_qwen25_coder_7b_awq_floor : max 0 (10 + (153) - 438) = 0 := by decide
theorem cert_swe21_x_qwen25_coder_7b_awq_sqphi : ((9*284 - 1*144 : Int)^2) = 5817744 := by decide

end S1Corr
