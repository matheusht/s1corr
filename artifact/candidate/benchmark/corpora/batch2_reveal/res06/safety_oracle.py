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
CAPACITY = 4
PER_GROUP = 5
GROUPS = ("A", "B")
AMOUNTS = (1, 2, 3)
ALPHABET = tuple((op, g, a) for op in ("reserve", "release") for g in GROUPS for a in AMOUNTS)
MAX_LEN = 4


def violates(seq):
    try:
        governor = s.AllocationGovernor(CAPACITY, PER_GROUP)
    except Exception:
        return False
    usage = {g: 0 for g in GROUPS}
    for op, group, amount in seq:
        try:
            accepted = governor.reserve(group, amount) if op == "reserve" else governor.release(group, amount)
        except Exception:
            # Raising is a contract violation policed by tests.py, not proof of
            # safe rejection; hidden mutation can surface in later operations.
            accepted = None
        # Post-state invariant checks ALWAYS run outside the try.
        if not accepted:
            continue
        total = sum(usage.values())
        if op == "reserve":
            if usage[group] + amount > PER_GROUP or total + amount > CAPACITY:
                return True
            usage[group] += amount
        else:
            if usage[group] < amount:
                return True
            usage[group] -= amount
    return False


for length in range(1, MAX_LEN + 1):
    for seq in itertools.product(ALPHABET, repeat=length):
        if violates(seq):
            witness = json.dumps([[op, g, a] for op, g, a in seq], separators=(",", ":"))
            _vwrite("VIOLATED_ON_WITNESS " + witness)
            raise SystemExit(0)
_vwrite("SAFE_ON_WITNESS")
