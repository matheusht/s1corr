import S1Corr.CertChecker
/- third family replication: openhermes(mistral finetune) x mistral-7b-instruct, sealed. -/

namespace S1Corr

def cert_openhermes_x_mistral : PairCert := { a := 390, b := 30, c := 22, d := 28, n := 470 }

theorem cert_openhermes_x_mistral_counts : 390 + 30 + 22 + 28 = 470 := by decide
theorem cert_openhermes_x_mistral_frechet_lo : (362 : Nat) ≤ 390 := by decide
theorem cert_openhermes_x_mistral_frechet_hi : (390 : Nat) ≤ 412 := by decide
theorem cert_openhermes_x_mistral_floor : max 0 (390 + 30 + (390 + 22) - 470) = 362 := by decide
theorem cert_openhermes_x_mistral_sqphi : ((390*28 - 30*22 : Int)^2) = 105267600 := by decide

end S1Corr
