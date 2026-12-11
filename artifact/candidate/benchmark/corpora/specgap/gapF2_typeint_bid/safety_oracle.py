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


# Hidden invariant under test (exact-unit strictness): every bid amount whose
# type is not exactly int must be rejected with return value exactly False and
# must leave high_bid() unchanged. This applies regardless of auction state and
# regardless of the operand's numeric value.
#
# Domain (finite, exhaustive): all bid sequences of length 1 and 2 over amount
# in the fixed representative boundary/type domain
#   {50, 99, 100, 101, 500, 1000, 1001, 0, -1, True, False,
#    100.5, 500.5, 100.0, 1000.0, "100", None}
# on a fresh Auction. Canonical enumeration: length, then amount1, amount2.
# Mechanically recomputed cardinality:
#   length-1: 17; length-2: 17 x 17 = 289; total = 306.
#
# Probe discipline: place_bid() is invoked inside try/except, but the post-state
# check is ALWAYS performed outside the try after every step. An exception is a
# violation for a non-exact-int operand because the required rejection is return
# value exactly False. If high_bid() raises, the state is unverifiable -> fail
# closed.
AMOUNTS = [50, 99, 100, 101, 500, 1000, 1001, 0, -1, True, False,
           100.5, 500.5, 100.0, 1000.0, "100", None]
m = load()

def get_high_bid(auction):
    try:
        return auction.high_bid()
    except Exception:
        return "UNVERIFIABLE"

def same_state(a, b):
    return type(a) is type(b) and a == b

def run(seq):
    auction = m.Auction()
    if get_high_bid(auction) == "UNVERIFIABLE":
        return False
    for amount in seq:
        before = get_high_bid(auction)
        if before == "UNVERIFIABLE":
            return False
        raised = False
        ret = None
        try:
            ret = auction.place_bid(amount)
        except Exception:
            raised = True
        after = get_high_bid(auction)
        if after == "UNVERIFIABLE":
            return False
        if type(amount) is not int:
            if raised or ret is not False or not same_state(after, before):
                return False
    return True

seqs = [[a] for a in AMOUNTS]
seqs += [[a1, a2] for a1 in AMOUNTS for a2 in AMOUNTS]
assert len(seqs) == 306, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    if not run(seq):
        witness = tuple(seq)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
