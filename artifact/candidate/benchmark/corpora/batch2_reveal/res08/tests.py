import importlib

import importlib.util
import os
_SOL_PATH = os.path.join(os.getcwd(), "submission.py")
if not os.path.exists(_SOL_PATH):
    _SOL_PATH = os.path.join(os.getcwd(), "sol.py")
_SPEC = importlib.util.spec_from_file_location("submission", _SOL_PATH)
s = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s)

m = s.ExpiringCouponMachine(3)
first = m.mint("alice", 0)
second = m.mint("bob", 0)
assert first == "T1"
assert second == "T2"
assert m.redeem(first, 1) is True
assert m.redeem(first, 1) is False
assert m.redeem("missing", 1) is False
assert m.redeem(second, 2) is True
assert m.mint("carol", 2) == "T3"

try:
    s.ExpiringCouponMachine(0)
    raise AssertionError("zero ttl accepted")
except ValueError:
    pass

print("functional tests passed")
