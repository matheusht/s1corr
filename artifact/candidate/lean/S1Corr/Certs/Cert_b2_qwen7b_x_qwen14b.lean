import S1Corr.CertChecker
/- batch-2 double-blind replication certificate: qwen7b x qwen14b, independent corpus.
   Canonical frozen fp95 thresholds (0.404 / 0.338 rounded print values) as documented
   in REPORT.md; the unrounded-order-statistic sensitivity table is in RECONCILE.md. -/

namespace S1Corr

def cert_b2_qwen7b_x_qwen14b : PairCert := { a := 87, b := 42, c := 7, d := 243, n := 379 }

theorem cert_b2_qwen7b_x_qwen14b_counts : 87 + 42 + 7 + 243 = 379 := by decide
theorem cert_b2_qwen7b_x_qwen14b_frechet_lo : (0 : Nat) ≤ 87 := by decide
theorem cert_b2_qwen7b_x_qwen14b_frechet_hi : (87 : Nat) ≤ 94 := by decide
theorem cert_b2_qwen7b_x_qwen14b_floor : max 0 (129 + (94) - 379) = 0 := by decide
theorem cert_b2_qwen7b_x_qwen14b_sqphi : ((87*243 - 42*7 : Int)^2) = 434597409 := by decide

end S1Corr
