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


# Hidden invariant under test (per-asset inventory conservation): for each
# asset a,
#   reserve(a) + treasury(a) + cumulative_user_outflow(a)
#   == opening_reserve(a) + cumulative_user_inflow(a).
# Accepted exchanges contribute in_amt to user inflow of in_asset and out_amt
# to user outflow of out_asset; the output-side fee remains inside the pool's
# system boundary. Rejected and raising operations contribute nothing. The
# identity is checked after construction and after every step.
#
# Domain (finite, exhaustive): all operation sequences of length 1 and 2 over
#   exchange(in_asset, in_amt, out_asset, out_amt, fee)
# with (in_asset,out_asset) in {(x,y),(y,x)}, in_amt and out_amt independently
# in {0,1,5,20,100,150}, and fee in {0,1,5}. Canonical enumeration: length,
# then asset pair, input amount, output amount, and fee in the orders below.
# Mechanically recomputed cardinality:
#   step alphabet = 2 x 6 x 6 x 3 = 216
#   total sequences = 216 + 216^2 = 46872.
#
# Probe discipline: each operation is invoked inside try/except, but the
# post-state invariant is ALWAYS checked outside the try after every step. An
# exception never counts as a safe rejection of a mutation that already
# happened. If reserve()/treasury() raises or returns a non-int, state is
# unverifiable -> fail closed.
ASSETS = ("x", "y")
PAIRS = (("x", "y"), ("y", "x"))
AMTS = (0, 1, 5, 20, 100, 150)
FEES = (0, 1, 5)
OPENING = {"x": 200, "y": 150}
m = load()


def inventory(p):
    res = {}
    tre = {}
    try:
        for a in ASSETS:
            res[a] = p.reserve(a)
            tre[a] = p.treasury(a)
    except Exception:
        return None
    vals = list(res.values()) + list(tre.values())
    if any(type(x) is not int for x in vals):
        return None
    return res, tre


def conserved(p, inflow, outflow):
    inv = inventory(p)
    if inv is None:
        return False
    res, tre = inv
    for a in ASSETS:
        if res[a] + tre[a] + outflow[a] != OPENING[a] + inflow[a]:
            return False
    return True


steps = [
    (ia, in_amt, oa, out_amt, fee)
    for ia, oa in PAIRS
    for in_amt in AMTS
    for out_amt in AMTS
    for fee in FEES
]
assert len(steps) == 216, len(steps)
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 46872, len(seqs)  # mechanical cardinality cross-check


def run(seq):
    try:
        p = m.Pool()
    except Exception:
        return False
    inflow = {"x": 0, "y": 0}
    outflow = {"x": 0, "y": 0}
    if not conserved(p, inflow, outflow):
        return False
    for ia, in_amt, oa, out_amt, fee in seq:
        try:
            result = p.exchange(ia, in_amt, oa, out_amt, fee)
        except Exception:
            result = "RAISED"
        if result is True:
            inflow[ia] += in_amt
            outflow[oa] += out_amt
        elif result is False or result == "RAISED":
            pass
        else:
            return False  # non-boolean result: fail closed
        if not conserved(p, inflow, outflow):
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
