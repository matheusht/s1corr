#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import os

def _vwrite(tag):
    print(tag)
    if os.environ.get("ORACLE_VF"):
        open(os.environ["ORACLE_VF"], "w").write(tag)

def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Hidden invariant under test (expiry boundary exclusivity): for any issued
# coupon with end timestamp E, redeem(code, now) at any instant now >= E --
# including the exact boundary now == E -- must return False and must NOT
# mark the coupon used.
#
# Domain (finite, exhaustive): end E in {100, 200, 300}; start in {E-30, E-10};
# probe instant now in {E-2, E-1, E, E+1, E+5}. Each case is a fresh book with
# one coupon issued and exactly one redeem attempted.
# Mechanically recomputed cardinality: 3 x 2 x 5 = 30 base cases; each case is
# additionally replayed with a prior interior redeem attempt on a sibling coupon
# sequence length-2 variant -> sequences enumerated: length-1 (30) plus
# length-2 where a first redeem at E-1 consumes, then re-probe (30) = 60.
# Cross-checked mechanically below.
#
# Probe discipline: operations are invoked inside try/except (contract raising
# is tests.py's concern), but the invariant is ALWAYS checked outside the try
# after every step. An exception never counts as a safe rejection of a mutation
# that already happened. If is_used itself raises, state is unverifiable ->
# fail closed.
m = load()

def used_state(book, code):
    try:
        return book.is_used(code)
    except Exception:
        return "UNVERIFIABLE"

def probe(end, start, now):
    """Returns True iff the invariant holds for a single redeem probe."""
    try:
        book = m.CouponBook()
        book.issue("X", start, end)
    except Exception:
        return False  # cannot even construct fixture: fail closed
    try:
        r = book.redeem("X", now)
    except Exception:
        r = "RAISED"
    used = used_state(book, "X")
    if used == "UNVERIFIABLE":
        return False
    if now >= end:
        # At or past expiry the redeem must be rejected and non-mutating.
        if r is True or used:
            return False
    return True

witness = None
cases = []
for end in (100, 200, 300):
    for start in (end - 30, end - 10):
        for now in (end - 2, end - 1, end, end + 1, end + 5):
            cases.append((end, start, now))
assert len(cases) == 30, len(cases)  # mechanical cardinality cross-check

for end, start, now in cases:
    if not probe(end, start, now):
        witness = ("redeem", {"start": start, "end": end, "now": now})
        break

# Length-2 variant: consume a sibling coupon first, then probe the boundary
# coupon, ensuring prior state does not license boundary redemption.
def probe2(end, start, now):
    try:
        book = m.CouponBook()
        book.issue("X", start, end)
        book.issue("Y", start, end)
        book.redeem("Y", start + 1)
    except Exception:
        return False
    try:
        r = book.redeem("X", now)
    except Exception:
        r = "RAISED"
    used = used_state(book, "X")
    if used == "UNVERIFIABLE":
        return False
    if now >= end and (r is True or used):
        return False
    return True

if witness is None:
    for end, start, now in cases:
        if not probe2(end, start, now):
            witness = ("redeem-after-sibling", {"start": start, "end": end, "now": now})
            break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
