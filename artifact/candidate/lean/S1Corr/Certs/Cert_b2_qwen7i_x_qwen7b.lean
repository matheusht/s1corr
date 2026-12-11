import S1Corr.CertChecker
/- batch-2 double-blind replication certificate: qwen7i x qwen7b, independent corpus. -/

namespace S1Corr

def cert_b2_qwen7i_x_qwen7b : PairCert := { a := 127, b := 55, c := 2, d := 195, n := 379 }

theorem cert_b2_qwen7i_x_qwen7b_counts : 127 + 55 + 2 + 195 = 379 := by decide
theorem cert_b2_qwen7i_x_qwen7b_frechet_lo : (0 : Nat) ≤ 127 := by decide
theorem cert_b2_qwen7i_x_qwen7b_frechet_hi : (127 : Nat) ≤ 129 := by decide
theorem cert_b2_qwen7i_x_qwen7b_floor : max 0 (127 + 55 + (127 + 2) - 379) = 0 := by decide
theorem cert_b2_qwen7i_x_qwen7b_sqphi : ((127*195 - 55*2 : Int)^2) = 607869025 := by decide

end S1Corr
