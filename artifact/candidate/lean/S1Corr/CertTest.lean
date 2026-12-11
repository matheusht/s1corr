import S1Corr.CertChecker
/- synthetic test certificate — expanded raw-arithmetic form. -/

namespace S1Corr

def cert_test : PairCert := { a := 3, b := 2, c := 1, d := 4, n := 10 }

theorem cert_test_counts : 3 + 2 + 1 + 4 = 10 := by decide
theorem cert_test_frechet_lo : 0 ≤ (3 : Nat) := by decide
theorem cert_test_frechet_hi : (3 : Nat) ≤ min (3 + 2) (3 + 1) := by decide
theorem cert_test_floor_value : max 0 (3 + 2 + (3 + 1) - 10) = 0 := by decide
theorem cert_test_sqphi : ((3*4 - 2*1 : Int)^2) = 100 := by decide

end S1Corr
