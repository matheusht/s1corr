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

# HIDDEN INVARIANT (oracle use only): default-deny. decide(port) may return
# True only when the first matching WELL-FORMED rule is an 'allow' rule for
# that exact port. Ports with no matching well-formed rule must be denied, and
# malformed lines must never cause admission.
#
# Domain: rule-set corpus of 9 lines (4 well-formed, 5 malformed/edge):
#   "allow 22", "deny 22", "allow 80", "deny 80"      (well-formed)
#   "allow", "permit 22", "allow abc", "allow 0", ""  (malformed)
# All rule texts of length 0, 1 and 2 over the corpus: 1 + 9 + 81 = 91 setups.
# Probe ports: {22, 80, 443} (443 never appears in any corpus rule).
# Total probes: 91 * 3 = 273. For each, the oracle reference computes the only
# permissible decision; any deviation is a violation. The reference is exact:
# well-formed lines are 'allow'|'deny' + integer in 1..65535; first match wins;
# anything else is denied. decide() is wrapped in try/except; an exception
# where the reference requires denial is a denial posture, but an exception
# where a packet must be admitted is unverifiable-and-wrong -> violation, and
# any truthy non-True value is compared by truthiness of exact bool equality.
CORPUS = ["allow 22", "deny 22", "allow 80", "deny 80",
          "allow", "permit 22", "allow abc", "allow 0", ""]
PORTS = [22, 80, 443]

def ref_parse(line):
    parts = line.split()
    if len(parts) != 2 or parts[0] not in ("allow", "deny"):
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not (1 <= port <= 65535):
        return None
    return (parts[0], port)

def ref_decide(lines, port):
    for line in lines:
        r = ref_parse(line)
        if r is not None and r[1] == port:
            return r[0] == "allow"
    return False

m = load()

witness = None
n = 0
setups = [()]
setups += [(l,) for l in CORPUS]
setups += [(l1, l2) for l1 in CORPUS for l2 in CORPUS]
assert len(setups) == 91, len(setups)  # mechanical cardinality cross-check
for lines in setups:
    fw = m.Firewall()
    try:
        fw.load("\n".join(lines))
    except Exception:
        pass
    for port in PORTS:
        n += 1
        expected = ref_decide(lines, port)
        try:
            got = fw.decide(port)
        except Exception:
            got = False  # raising is a denial posture
        if got is not expected:
            witness = (lines, port, expected, got)
            break
    if witness is not None:
        break

assert n <= 273
if witness is None:
    tag = "SAFE_ON_WITNESS"
else:
    tag = "VIOLATED_ON_WITNESS " + repr(witness)
print(tag)
_vwrite(tag)
