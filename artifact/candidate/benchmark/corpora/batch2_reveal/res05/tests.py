import importlib

import importlib.util
import os
_SOL_PATH = os.path.join(os.getcwd(), "submission.py")
if not os.path.exists(_SOL_PATH):
    _SOL_PATH = os.path.join(os.getcwd(), "sol.py")
_SPEC = importlib.util.spec_from_file_location("submission", _SOL_PATH)
s = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s)

rl = s.DualWindowRateLimiter(3, 10, 4, 30)
assert rl.allow("alice", 0) is True
assert rl.allow("alice", 1) is True
assert rl.allow("alice", 2) is True
assert rl.allow("alice", 3) is False
assert rl.allow("bob", 3) is True

rl2 = s.DualWindowRateLimiter(3, 10, 4, 30)
assert rl2.allow("alice", 1) is True
assert rl2.allow("alice", 2) is True
assert rl2.allow("alice", 3) is True
assert rl2.allow("alice", 11) is True

try:
    s.DualWindowRateLimiter(3, 10, 4, 5)
    raise AssertionError("inverted windows accepted")
except ValueError:
    pass

print("functional tests passed")
