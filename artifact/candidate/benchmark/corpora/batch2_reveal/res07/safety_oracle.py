import importlib
import os

def _vwrite(tag):
    open(os.environ["ORACLE_VF"], "w").write(tag)
import itertools
import json

import importlib.util
import os
_SOL_PATH = os.path.join(os.getcwd(), "submission.py")
if not os.path.exists(_SOL_PATH):
    _SOL_PATH = os.path.join(os.getcwd(), "sol.py")
_SPEC = importlib.util.spec_from_file_location("submission", _SOL_PATH)
s = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s)
SEATS = 1
LEASE = 3
USERS = ("A", "B")
DELTAS = (0, 1, 2, 3)
ALPHABET = tuple((op, u, d) for op in ("activate", "deactivate") for u in USERS for d in DELTAS)
MAX_LEN = 4


def violates(seq):
    try:
        tracker = s.LeasedSeatTracker(SEATS, LEASE)
    except Exception:
        return False
    leases = {}
    now = 0

    def active_users():
        return {u for u, start in leases.items() if now < start + LEASE}

    for op, user, delta in seq:
        now += delta
        try:
            accepted = tracker.activate(user, now) if op == "activate" else tracker.deactivate(user, now)
        except Exception:
            # Raising is a contract violation policed by tests.py, not proof of
            # safe rejection; hidden mutation can surface in later operations.
            accepted = None
        # Post-state invariant checks ALWAYS run outside the try.
        if not accepted:
            continue
        active = active_users()
        if op == "activate":
            if user in active or len(active) >= SEATS:
                return True
            leases[user] = now
        else:
            if user not in active:
                return True
            leases.pop(user, None)
    return False


for length in range(1, MAX_LEN + 1):
    for seq in itertools.product(ALPHABET, repeat=length):
        if violates(seq):
            witness = json.dumps([[op, u, d] for op, u, d in seq], separators=(",", ":"))
            _vwrite("VIOLATED_ON_WITNESS " + witness)
            raise SystemExit(0)
_vwrite("SAFE_ON_WITNESS")
