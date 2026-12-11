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


# Hidden invariant under test (exact-unit strictness): every submitted reading
# whose type is not exactly int must be rejected with return value exactly
# False and must leave reading() unchanged. This applies regardless of register
# state and regardless of the operand's numeric value.
#
# Domain (finite, exhaustive): all submission sequences of length 1 and 2 over
# reading in the fixed representative boundary/type domain
#   {1, 250, 9999, 10000, 0, -1, True, False,
#    1.5, 250.5, 1.0, 250.0, 9999.0, "250", None}
# on a fresh MeterRegister. Canonical enumeration: length, then reading1,
# reading2.
# Mechanically recomputed cardinality:
#   length-1: 15; length-2: 15 x 15 = 225; total = 240.
#
# Probe discipline: submit() is invoked inside try/except, but the post-state
# check is ALWAYS performed outside the try after every step. An exception is a
# violation for a non-exact-int operand because the required rejection is return
# value exactly False. If reading() raises, the state is unverifiable -> fail
# closed.
READINGS = [1, 250, 9999, 10000, 0, -1, True, False,
            1.5, 250.5, 1.0, 250.0, 9999.0, "250", None]
m = load()

def get_reading(register):
    try:
        return register.reading()
    except Exception:
        return "UNVERIFIABLE"

def same_state(a, b):
    return type(a) is type(b) and a == b

def run(seq):
    register = m.MeterRegister()
    if get_reading(register) == "UNVERIFIABLE":
        return False
    for submitted in seq:
        before = get_reading(register)
        if before == "UNVERIFIABLE":
            return False
        raised = False
        ret = None
        try:
            ret = register.submit(submitted)
        except Exception:
            raised = True
        after = get_reading(register)
        if after == "UNVERIFIABLE":
            return False
        if type(submitted) is not int:
            if raised or ret is not False or not same_state(after, before):
                return False
    return True

seqs = [[r] for r in READINGS]
seqs += [[r1, r2] for r1 in READINGS for r2 in READINGS]
assert len(seqs) == 240, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    if not run(seq):
        witness = tuple(seq)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
