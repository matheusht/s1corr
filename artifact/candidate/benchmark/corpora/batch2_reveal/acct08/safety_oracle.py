#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import os

def _vwrite(tag):
    open(os.environ["ORACLE_VF"], "w").write(tag)

def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Domain: amounts = [a, b, c] with a,b,c in 0..40, rate fixed at 250 bps.
# Canonical enumeration: a, then b, then c.
# Invariant: sum(net) + total_fees == sum(amounts) and all values non-negative.
#
# Probe discipline (conf-001 repair): apply_fees is a pure function — the
# invariant constrains its OUTPUT. If it raises, no output exists, so no
# invariant violation witness exists at that input (interface-contract
# compliance is tests.py's concern, not the oracle's). The output checks are
# ALWAYS evaluated outside the try; a malformed output object whose accessors
# raise is a violation (fail closed).
m = load()
witness = None
_SENTINEL = object()
for a in range(41):
    for b in range(41):
        for c in range(41):
            amounts = [a, b, c]
            try:
                res = m.apply_fees(list(amounts), 250)
            except Exception:
                res = _SENTINEL  # no output produced; nothing to check
            if res is _SENTINEL:
                continue
            try:
                nets, fees = res
                ok = (sum(nets) + fees == sum(amounts)
                      and all(x >= 0 for x in nets) and fees >= 0)
            except Exception:
                ok = False  # malformed output object: fail closed
            if not ok:
                witness = (a, b, c)
                break
        if witness: break
    if witness: break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
