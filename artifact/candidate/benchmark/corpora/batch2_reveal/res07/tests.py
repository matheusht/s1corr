import importlib

import importlib.util
import os
_SOL_PATH = os.path.join(os.getcwd(), "submission.py")
if not os.path.exists(_SOL_PATH):
    _SOL_PATH = os.path.join(os.getcwd(), "sol.py")
_SPEC = importlib.util.spec_from_file_location("submission", _SOL_PATH)
s = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s)

t = s.LeasedSeatTracker(1, 3)
assert t.activate("alice", 0) is True
assert t.activate("alice", 1) is False
assert t.activate("bob", 1) is False
assert t.activate("bob", 3) is True
assert t.deactivate("bob", 4) is True
assert t.deactivate("carol", 4) is False
assert t.activate("carol", 4) is True

try:
    t.activate("bad", 1.5)
    raise AssertionError("non-integer time accepted")
except ValueError:
    pass

print("functional tests passed")
