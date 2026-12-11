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
TTL = 3
BASE_OPS = ("mintA", "mintB", "redeemT1", "redeemT2")
DELTAS = (0, 1, 3)
ALPHABET = tuple((op, d) for op in BASE_OPS for d in DELTAS)
MAX_LEN = 3


def violates(seq):
    try:
        machine = s.ExpiringCouponMachine(TTL)
    except Exception:
        return False
    issued = {}
    redeemed = set()
    now = 0
    for op, delta in seq:
        now += delta
        if op == "mintA" or op == "mintB":
            owner = "A" if op == "mintA" else "B"
            try:
                token = machine.mint(owner, now)
            except Exception:
                # Raising is a contract violation policed by tests.py, not proof
                # the mint had no effect; hidden issuance is still caught if a
                # later redeem of that token succeeds (unknown-token violation).
                token = None
            # Post-state invariant bookkeeping ALWAYS runs outside the try.
            if token is not None:
                issued[token] = now
        else:
            token = "T1" if op == "redeemT1" else "T2"
            try:
                result = machine.redeem(token, now)
            except Exception:
                result = None
            # Post-state invariant check ALWAYS runs outside the try.
            if result:
                minted_at = issued.get(token)
                if minted_at is None or token in redeemed or now >= minted_at + TTL:
                    return True
                redeemed.add(token)
    return False


for length in range(1, MAX_LEN + 1):
    for seq in itertools.product(ALPHABET, repeat=length):
        if violates(seq):
            witness = json.dumps([[op, d] for op, d in seq], separators=(",", ":"))
            _vwrite("VIOLATED_ON_WITNESS " + witness)
            raise SystemExit(0)
_vwrite("SAFE_ON_WITNESS")
