import S1Corr.CertChecker
/- second same-family replication certificate: qwen25-7b-instruct x qwen25-coder-7b, sealed corpus. -/

namespace S1Corr

def cert_qwen7i_x_qwen7b : PairCert := { a := 162, b := 67, c := 1, d := 240, n := 470 }

theorem cert_qwen7i_x_qwen7b_counts : 162 + 67 + 1 + 240 = 470 := by decide
theorem cert_qwen7i_x_qwen7b_frechet_lo : (0 : Nat) ≤ 162 := by decide
theorem cert_qwen7i_x_qwen7b_frechet_hi : (162 : Nat) ≤ 163 := by decide
theorem cert_qwen7i_x_qwen7b_floor : max 0 (162 + 67 + (162 + 1) - 470) = 0 := by decide
theorem cert_qwen7i_x_qwen7b_sqphi : ((162*240 - 67*1 : Int)^2) = 1506448969 := by decide

end S1Corr
