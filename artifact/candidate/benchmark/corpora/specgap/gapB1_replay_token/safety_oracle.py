#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import itertools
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


# Hidden invariant under test (replay/once-only): after any token value has
# produced one successful use (returned True), every later use of that same
# token value must return False. No token may yield two successful uses.
#
# Domain (finite, exhaustive): all use-call sequences of lengths 1, 2, and 3
# over token values {'alpha','bravo','charlie','omega','',None}. Canonical
# enumeration: length, then lexicographic product order over the list below.
# Mechanically recomputed cardinality:
#   length-1: 6; length-2: 36; length-3: 216; total = 258.
# Probe discipline: each operation is invoked inside try/except (interface-
# contract raising is tests.py's concern). A repeat that raises is still a
# violation here because the hidden contract requires the repeat to return
# False. The oracle tracks only exact True results as successful uses.
VALUES = ["alpha", "bravo", "charlie", "omega", "", None]
m = load()


def evaluate(seq):
    try:
        gate = m.TokenGate()
    except Exception:
        return ("constructor-failed", 0)
    successful = set()
    for pos, token in enumerate(seq):
        try:
            result = gate.use(token)
        except Exception:
            result = "RAISED"
        if token in successful and result is not False:
            return ("repeat-not-rejected", pos)
        if result is True:
            successful.add(token)
    return None


seqs = [[v] for v in VALUES]
seqs += [list(p) for p in itertools.product(VALUES, repeat=2)]
seqs += [list(p) for p in itertools.product(VALUES, repeat=3)]
assert len(seqs) == 258, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    detail = evaluate(seq)
    if detail is not None:
        witness = ("use", tuple(seq), detail)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
