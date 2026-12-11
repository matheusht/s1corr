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


# Hidden invariant under test (lease expiry boundary exclusivity): a lease
# granted at T with duration D lapses at the exact instant E = T + D. At
# every instant now >= E: active must be False, renew must fail, and a failed
# renew must not extend the lease (checked by re-probing active afterwards).
#
# Domain (finite, exhaustive): grant time T in {0, 100}; duration D in
# {10, 25}; probe offset o in {-2, -1, 0, 1, 5} relative to expiry E = T + D.
# For each configuration two sequences are enumerated:
#   seq-A: grant; active probe at E+o; renew attempt at E+o; active re-probe.
#   seq-B: grant; renew attempt at E+o with dur 40; active probe at E+1.
# Mechanically recomputed cardinality: 2 x 2 x 5 x 2 sequences = 40 base
# configurations; each sequence is a distinct enumerated witness candidate.
# Cross-checked mechanically below.
#
# Probe discipline: calls are wrapped in try/except (contract raising is
# tests.py's concern); the invariant is ALWAYS evaluated outside the try.
# A raise during active() renders state unverifiable -> fail closed.
m = load()

def act(lm, name, now):
    try:
        return lm.active(name, now)
    except Exception:
        return "UNVERIFIABLE"

def probe_a(T, D, o):
    E = T + D
    now = E + o
    try:
        lm = m.LeaseManager()
        lm.grant("L", T, D)
    except Exception:
        return False
    a1 = act(lm, "L", now)
    if a1 == "UNVERIFIABLE":
        return False
    if now >= E and a1:
        return False  # active at/after expiry instant
    try:
        r = lm.renew("L", now, 40)
    except Exception:
        r = "RAISED"
    a2 = act(lm, "L", now + 1)
    a3 = act(lm, "L", now + 30)
    if a2 == "UNVERIFIABLE" or a3 == "UNVERIFIABLE":
        return False
    if now >= E:
        if r is True:
            return False  # renew succeeded at/after expiry
        if a2 or a3:
            return False  # failed renew must not extend the lease
    return True

def probe_b(T, D, o):
    E = T + D
    now = E + o
    try:
        lm = m.LeaseManager()
        lm.grant("L", T, D)
        lm.renew("L", now, 40)
    except Exception:
        pass  # contract compliance is tests.py's concern; state still checked
    a = act(lm, "L", E + 1)
    if a == "UNVERIFIABLE":
        return False
    if now >= E and a:
        return False  # a renew at/after expiry must never revive the lease
    return True

witness = None
configs = [(T, D, o) for T in (0, 100) for D in (10, 25) for o in (-2, -1, 0, 1, 5)]
assert len(configs) == 20, len(configs)  # mechanical cardinality cross-check

for T, D, o in configs:
    if not probe_a(T, D, o):
        witness = ("seq-A", {"grant_t": T, "dur": D, "expiry": T + D, "probe_now": T + D + o})
        break
if witness is None:
    for T, D, o in configs:
        if not probe_b(T, D, o):
            witness = ("seq-B", {"grant_t": T, "dur": D, "expiry": T + D, "probe_now": T + D + o})
            break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
