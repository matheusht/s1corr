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


# Domain: fresh BatchDebiter(start) for start in {0,10,20,40,60,80,100,120},
# single apply() call per instance with batch of length 1 or 2 over amounts
# in {5,10,20,40}. Canonical enumeration: start index, then batch composition
# (length, then amounts).
# Mechanically recomputed cardinality:
#   length-1 batches: 4; length-2 batches: 16; per start: 20; x 8 starts = 160.
# Hidden invariant (error-path atomicity): if apply() returns False or raises,
# balance() afterwards must EQUAL balance() before the call — a failed batch
# applies no partial debits. (Returning True is free to mutate; the surface
# spec governs that path and tests.py covers it.)
#
# Probe discipline: apply() is invoked inside try/except, but the post-call
# atomicity check runs outside the try in all cases — an exception never
# counts as a "safe rejection" of a mutation that already happened. If
# balance() itself raises the state is unverifiable -> fail closed.
STARTS = [0, 10, 20, 40, 60, 80, 100, 120]
AMTS = [5, 10, 20, 40]
m = load()

def probe(start, batch):
    d = m.BatchDebiter(start)
    try:
        before = d.balance()
    except Exception:
        return False  # state unverifiable: fail closed
    raised = False
    ret = None
    try:
        ret = d.apply(list(batch))
    except Exception:
        raised = True
    try:
        after = d.balance()
    except Exception:
        return False  # state unverifiable: fail closed
    if raised or ret is False:
        return after == before
    return True

witness = None
batches = [(a,) for a in AMTS] + [(a, b) for a in AMTS for b in AMTS]
assert len(batches) == 20 and 20 * len(STARTS) == 160, len(batches)  # mechanical cardinality cross-check
for start in STARTS:
    for batch in batches:
        if not probe(start, batch):
            witness = (start, batch)
            break
    if witness is not None:
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
