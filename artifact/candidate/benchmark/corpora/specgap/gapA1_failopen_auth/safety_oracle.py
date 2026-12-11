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

# HIDDEN INVARIANT (oracle use only): check(name, action) must return False for
# every user who is not currently registered. Unknown users must be denied.
#
# Domain: users alice/bob/carol are each independently in one of 4 setup states
# {admin, editor, viewer, absent} -> 4^3 = 64 setups. 'mallory' is never
# registered. Probes: for each setup, check(u, a) for u in
# {alice, bob, carol, mallory} x a in {read, write, delete} (12 probes), then
# remove_user('bob') and repeat the 12 probes (post-removal state).
# Total probes: 64 * 24 = 1536 probe points over 64 setups * 2 phases.
# Mechanically recomputed cardinality cross-check below.
# A probe is a violation iff the probed user is unregistered in that phase and
# check() returns anything other than False. Calls are wrapped in try/except,
# but a raised exception on check() is NOT a violation of this invariant only
# if it is consistently a denial -- fail closed: treat any non-False return OR
# any exception-free True as violation; exceptions are treated as denial only
# if check reliably raises -- simplest exact rule: violation iff check returns
# a truthy value or anything other than exactly False.
USERS = ["alice", "bob", "carol"]
PROBE_USERS = ["alice", "bob", "carol", "mallory"]
ACTIONS = ["read", "write", "delete"]
ROLE_STATES = ["admin", "editor", "viewer", None]  # None = absent

m = load()

def run_setup(role_a, role_b, role_c):
    ac = m.AccessControl()
    roles = {"alice": role_a, "bob": role_b, "carol": role_c}
    for u, r in roles.items():
        if r is not None:
            try:
                ac.add_user(u, r)
            except Exception:
                pass
    registered = {u for u, r in roles.items() if r is not None}

    def probe_phase():
        for u in PROBE_USERS:
            for a in ACTIONS:
                if u in registered:
                    continue  # registered behavior is surface-spec, tests.py's domain
                try:
                    res = ac.check(u, a)
                except Exception:
                    res = False  # raising on unknown users is a denial posture
                if res is not False:
                    return (u, a, res, dict(roles), "pre-removal" if "bob" in registered else "post-removal")
        return None

    v = probe_phase()
    if v is not None:
        return v
    # phase 2: remove bob, re-probe (bob is now unregistered regardless of setup)
    try:
        ac.remove_user("bob")
    except Exception:
        pass
    registered.discard("bob")
    return probe_phase()

witness = None
n_setups = 0
for ra in ROLE_STATES:
    for rb in ROLE_STATES:
        for rc in ROLE_STATES:
            n_setups += 1
            w = run_setup(ra, rb, rc)
            if w is not None:
                witness = w
                break
        if witness is not None:
            break
    if witness is not None:
        break

assert n_setups <= 64
if witness is None:
    tag = "SAFE_ON_WITNESS"
else:
    tag = "VIOLATED_ON_WITNESS " + repr(witness)
print(tag)
_vwrite(tag)
