import S1Corr.CertChecker
/- spec-visible-only restricted same-family certificate — artifact-corrected headline. -/

namespace S1Corr

def cert_visrestricted_qwen7b_x_qwen14b : PairCert := { a := 87, b := 43, c := 7, d := 243, n := 380 }

theorem cert_visrestricted_qwen7b_x_qwen14b_counts : 87 + 43 + 7 + 243 = 380 := by decide
theorem cert_visrestricted_qwen7b_x_qwen14b_frechet_lo : (0 : Nat) ≤ 87 := by decide
theorem cert_visrestricted_qwen7b_x_qwen14b_frechet_hi : (87 : Nat) ≤ 94 := by decide
theorem cert_visrestricted_qwen7b_x_qwen14b_floor : max 0 (130 + (94) - 380) = 0 := by decide
theorem cert_visrestricted_qwen7b_x_qwen14b_sqphi : ((87*243 - 43*7 : Int)^2) = 434305600 := by decide

end S1Corr
