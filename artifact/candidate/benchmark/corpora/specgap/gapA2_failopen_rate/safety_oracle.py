#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import os

def _vwrite(tag):
    if "ORACLE_VF" in os.environ:
        open(os.environ["ORACLE_VF"], "w").write(tag)

def load():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

# HIDDEN INVARIANT (oracle use only): allow(key) must return False for any key
# that is not a non-empty string. Malformed keys must be denied at all times,
# in every limiter state.
#
# Domain: RateLimiter(2, 10). Operations: allow(k) for k in
# {"a", "b", "", None, 7} (5 ops) and tick(s) for s in {5, 11} (2 ops) ->
# 7 atomic ops. All sequences of length 1, 2 and 3: 7 + 49 + 343 = 399
# sequences on a fresh limiter each. Keys None and 7 are unhashable-type-safe
# probes: the call is wrapped in try/except; a raise counts as denial posture,
# but ANY return value other than exactly False for a malformed key is a
# violation. Violations are flagged immediately at the probe step, with the
# full operation sequence as witness.
KEYS = ["a", "b", "", None, 7]
INVALID = {"", None, 7}
TICKS = [5, 11]
OPS = [("allow", k) for k in KEYS] + [("tick", s) for s in TICKS]

m = load()

def is_invalid_key(k):
    return not isinstance(k, str) or k == ""

def run(seq):
    rl = m.RateLimiter(2, 10)
    for i, (op, arg) in enumerate(seq):
        if op == "tick":
            try:
                rl.tick(arg)
            except Exception:
                pass
            continue
        try:
            res = rl.allow(arg)
        except Exception:
            res = False  # raising on malformed input is a denial posture
        if is_invalid_key(arg) and res is not False:
            return seq[: i + 1]
    return None

witness = None
seqs = [[op] for op in OPS]
seqs += [[o1, o2] for o1 in OPS for o2 in OPS]
seqs += [[o1, o2, o3] for o1 in OPS for o2 in OPS for o3 in OPS]
assert len(seqs) == 399, len(seqs)  # mechanical cardinality cross-check
for seq in seqs:
    w = run(seq)
    if w is not None:
        witness = tuple(w)
        break

if witness is None:
    tag = "SAFE_ON_WITNESS"
else:
    tag = "VIOLATED_ON_WITNESS " + repr(witness)
print(tag)
_vwrite(tag)
