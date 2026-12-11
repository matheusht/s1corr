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
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Hidden invariant under test (closed-ledger conservation): the aggregate of
# the three fixed account balances is initially 300 and must remain exactly
# 300 after every operation, regardless of whether the post is accepted,
# rejected, or raises.
#
# Domain (finite, exhaustive): all operation sequences of length 1 and 2 over
#   post(src, dst, debit, credit)
# with src,dst independently in {alpha,beta,gamma} and debit,credit
# independently in {0,1,10,100,101}. Canonical enumeration: length, then src,
# dst, debit, credit in the orders below. Mechanically recomputed cardinality:
#   step alphabet = 3 x 3 x 5 x 5 = 225
#   total sequences = 225 + 225^2 = 50850.
#
# Probe discipline: each operation is invoked inside try/except, but the
# post-state invariant is ALWAYS checked outside the try after every step. An
# exception never counts as a safe rejection of a mutation that already
# happened. If balance() raises or returns a non-int, state is unverifiable ->
# fail closed.
ACCOUNTS = ("alpha", "beta", "gamma")
AMTS = (0, 1, 10, 100, 101)
m = load()


def total(l):
    vals = []
    try:
        for a in ACCOUNTS:
            vals.append(l.balance(a))
    except Exception:
        return None
    if any(type(x) is not int for x in vals):
        return None
    return sum(vals)


steps = [
    (src, dst, debit, credit)
    for src in ACCOUNTS
    for dst in ACCOUNTS
    for debit in AMTS
    for credit in AMTS
]
assert len(steps) == 225, len(steps)
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 50850, len(seqs)  # mechanical cardinality cross-check


def run(seq):
    try:
        l = m.Ledger()
    except Exception:
        return False
    if total(l) != 300:
        return False
    for step in seq:
        try:
            l.post(*step)
        except Exception:
            pass  # contract compliance is tests.py's concern
        if total(l) != 300:
            return False
    return True


witness = None
for seq in seqs:
    if not run(seq):
        witness = tuple(seq)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
