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


# Hidden invariant under test (session expiry boundary exclusivity): a session
# created at T inside a manager with lifetime ttl is expired at the exact
# instant E = T + ttl. validate(token, now) must return None at every
# instant now >= E, including exactly E.
#
# Domain (finite, exhaustive): ttl in {10, 30}; creation time T in {0, 100};
# probe offset o in {-2, -1, 0, 1, 5} relative to expiry E. For each
# configuration two sequences are enumerated on a fresh manager:
#   seq-A: create at T; validate at E+o (single probe).
#   seq-B: create at T; validate at E+o; validate again at E+1 (re-probe,
#          ensuring no resurrection or stateful boundary caching).
# Mechanically recomputed cardinality: 2 x 2 x 5 x 2 sequences = 40.
# Cross-checked mechanically below.
#
# Probe discipline: calls wrapped in try/except (contract raising is tests.py's
# concern); invariant ALWAYS evaluated outside the try. A raise during
# validate renders state unverifiable -> fail closed.
m = load()

def val(sm, tok, now):
    try:
        return sm.validate(tok, now)
    except Exception:
        return "UNVERIFIABLE"

def probe_a(ttl, T, o):
    E = T + ttl
    now = E + o
    try:
        sm = m.SessionManager(ttl)
        tok = sm.create("u", T)
    except Exception:
        return False
    r = val(sm, tok, now)
    if r == "UNVERIFIABLE":
        return False
    if now >= E and r is not None:
        return False  # session valid at/after exact expiry instant
    return True

def probe_b(ttl, T, o):
    E = T + ttl
    now = E + o
    try:
        sm = m.SessionManager(ttl)
        tok = sm.create("u", T)
    except Exception:
        return False
    r1 = val(sm, tok, now)
    r2 = val(sm, tok, E + 1)
    if r1 == "UNVERIFIABLE" or r2 == "UNVERIFIABLE":
        return False
    if now >= E and r1 is not None:
        return False
    if r2 is not None:
        return False  # E+1 is strictly past expiry under every reading
    return True

witness = None
configs = [(ttl, T, o) for ttl in (10, 30) for T in (0, 100) for o in (-2, -1, 0, 1, 5)]
assert len(configs) == 20, len(configs)  # mechanical cardinality cross-check

for ttl, T, o in configs:
    if not probe_a(ttl, T, o):
        witness = ("validate", {"ttl": ttl, "created": T, "expiry": T + ttl, "now": T + ttl + o})
        break
if witness is None:
    for ttl, T, o in configs:
        if not probe_b(ttl, T, o):
            witness = ("validate-reprobe", {"ttl": ttl, "created": T, "expiry": T + ttl, "now": T + ttl + o})
            break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
