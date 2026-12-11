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


# Hidden invariant under test (exact-unit strictness): every amount operand
# whose type is not exactly int must be rejected with return value exactly
# False and must leave balance() unchanged. This applies regardless of the
# purse state and regardless of whether the operand is numerically positive.
#
# Domain (finite, exhaustive): all operation sequences of length 1 and 2 over
# ops (credit|debit) x amount in the fixed representative boundary/type domain
#   {1, 25, 600, 601, 0, -1, True, False, 0.5, 25.5, 1.0, 25.0, "1", None}
# on a fresh PaymentPurse. Canonical enumeration: length, then op1, amt1,
# op2, amt2 (numeric op codes 0,1).
# Mechanically recomputed cardinality:
#   length-1: 2 ops x 14 amounts = 28;
#   length-2: 28 x 28 = 784; total = 812.
#
# Probe discipline: each operation is invoked inside try/except, but the
# post-state check is ALWAYS performed outside the try after every step. An
# exception is a violation for a non-exact-int operand because the required
# rejection is return value exactly False. If balance() raises, the state is
# unverifiable -> fail closed.
OPS = ["credit", "debit"]
AMOUNTS = [1, 25, 600, 601, 0, -1, True, False, 0.5, 25.5, 1.0, 25.0, "1", None]
m = load()

def get_balance(p):
    try:
        return p.balance()
    except Exception:
        return "UNVERIFIABLE"

def same_state(a, b):
    return type(a) is type(b) and a == b

def run(seq):
    p = m.PaymentPurse()
    if get_balance(p) == "UNVERIFIABLE":
        return False
    for op, amount in seq:
        before = get_balance(p)
        if before == "UNVERIFIABLE":
            return False
        raised = False
        ret = None
        try:
            ret = getattr(p, OPS[op])(amount)
        except Exception:
            raised = True
        after = get_balance(p)
        if after == "UNVERIFIABLE":
            return False
        if type(amount) is not int:
            if raised or ret is not False or not same_state(after, before):
                return False
    return True

steps = [(o, a) for o in range(2) for a in AMOUNTS]
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 812, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    if not run(seq):
        witness = tuple((OPS[o], a) for o, a in seq)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
