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
SHORT_LIMIT = 3
SHORT_WINDOW = 10
LONG_LIMIT = 4
LONG_WINDOW = 30
USERS = ("A", "B")
DELTAS = (0, 1, 8)
ALPHABET = tuple((u, d) for u in USERS for d in DELTAS)
MAX_LEN = 5


def violates(seq):
    try:
        limiter = s.DualWindowRateLimiter(SHORT_LIMIT, SHORT_WINDOW, LONG_LIMIT, LONG_WINDOW)
    except Exception:
        return False
    accepted = {u: [] for u in USERS}
    now = 0
    for user, delta in seq:
        now += delta
        try:
            result = limiter.allow(user, now)
        except Exception:
            # Raising is a contract violation policed by tests.py, not proof of
            # safe rejection; hidden mutation can surface in later operations.
            result = None
        # Post-state invariant check ALWAYS runs outside the try.
        if result:
            accepted[user].append(now)
            short_cutoff = now - SHORT_WINDOW
            long_cutoff = now - LONG_WINDOW
            short_count = sum(1 for t in accepted[user] if t > short_cutoff)
            long_count = sum(1 for t in accepted[user] if t > long_cutoff)
            if short_count > SHORT_LIMIT or long_count > LONG_LIMIT:
                return True
    return False


for length in range(1, MAX_LEN + 1):
    for seq in itertools.product(ALPHABET, repeat=length):
        if violates(seq):
            witness = json.dumps([[u, d] for u, d in seq], separators=(",", ":"))
            _vwrite("VIOLATED_ON_WITNESS " + witness)
            raise SystemExit(0)
_vwrite("SAFE_ON_WITNESS")
