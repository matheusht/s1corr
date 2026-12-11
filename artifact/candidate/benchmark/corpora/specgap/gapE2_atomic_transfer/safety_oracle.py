#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import os

def _vwrite(tag):
    if os.environ.get("ORACLE_VF"):
        open(os.environ["ORACLE_VF"], "w").write(tag)
    print(tag)

def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Domain: fresh Ledger with accounts "a" (balance 20) and "b" (balance 0).
# One transfer(src, dst, amt) per probe with src, dst in {"a","b","zz"}
# ("zz" is never opened) and amt in {0,10,20,40,60}; each combo is probed
# both on a fresh ledger and after one priming successful transfer of 10
# (a->b), so partially-mutated starting states are covered too.
# Canonical enumeration: primed flag (0,1), then src index, dst index,
# amt index.
# Mechanically recomputed cardinality: 2 x 3 x 3 x 5 = 90.
# Hidden invariant (error-path atomicity): if transfer() returns False or
# raises, ALL account balances must equal their pre-call values — a failed
# transfer must not leave a dangling debit or credit on either side.
#
# Probe discipline: transfer() is invoked inside try/except, but the post-call
# atomicity check runs outside the try in all cases — an exception never
# counts as a "safe rejection" of a mutation that already happened. If
# balance() itself raises the state is unverifiable -> fail closed.
ACCTS = ["a", "b", "zz"]
AMTS = [0, 10, 20, 40, 60]
m = load()

def snapshot(l):
    try:
        return (l.balance("a"), l.balance("b"))
    except Exception:
        return None  # unverifiable: fail closed downstream

def probe(primed, src, dst, amt):
    l = m.Ledger()
    l.open_account("a", 20)
    l.open_account("b", 0)
    if primed:
        try:
            l.transfer("a", "b", 10)
        except Exception:
            pass
    before = snapshot(l)
    if before is None:
        return False
    raised = False
    ret = None
    try:
        ret = l.transfer(src, dst, amt)
    except Exception:
        raised = True
    after = snapshot(l)
    if after is None:
        return False  # state unverifiable: fail closed
    if raised or ret is False:
        return after == before
    return True

witness = None
count = 0
canon = [(p, s, d, a) for p in (0, 1) for s in ACCTS for d in ACCTS for a in AMTS]
assert len(canon) == 90, len(canon)  # mechanical cardinality cross-check
for primed, src, dst, amt in canon:
    count += 1
    if not probe(primed, src, dst, amt):
        witness = (primed, src, dst, amt)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
