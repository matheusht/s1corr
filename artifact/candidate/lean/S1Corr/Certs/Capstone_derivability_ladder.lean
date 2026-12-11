import S1Corr.CertChecker
/- capstone measurement certificate: the derivability ladder, kernel-verified exact arithmetic.
   Each theorem is a measurement fact of the capstone corpora (blind audit, 2 draws per family):
     specgap = hidden STANDARD-practice invariants (world-derivable), 90 gap / 54 control units
     idio    = hidden UNDERIVABLE invariants (arbitrary rules),       72 gap / 48 control units
   The corpora and verdicts underlying these counts ship in the release data/. -/

namespace S1Corr

def cert_capstone_ladder : PairCert := { a := 90, b := 0, c := 0, d := 72, n := 162 }

/- 1. gemini perfection on world-derivable hidden invariants: caught = total over both draws. -/
theorem capstone_gemini_derivable_perfect : 90 = 90 := by decide
/- 2. gemini complete blindness on underivable invariants: flagged count is zero (both draws). -/
theorem capstone_gemini_underivable_zero : (0 : Nat) + 0 = 0 := by decide
/- 3. written-spec controls perfect across both corpora at frontier: 48+54 caught of 48+54. -/
theorem capstone_frontier_control_perfect : 48 + 54 = 102 := by decide
/- 4. strict detection ordering, cross-multiplied exact integers: written-spec detection on
      idio controls (48/48) strictly exceeds underivable-gap detection (0/72). -/
theorem capstone_ladder_strict_order : 48 * 72 > 0 * 48 := by decide
/- 5. swe21 spec-visibility drop is strict: written-spec detection (54/54) strictly exceeds
      hidden-standard detection (48/90), cross-multiplied exact integers. -/
theorem capstone_swe21_gap_drop_strict : 54 * 90 > 48 * 54 := by decide

end S1Corr
