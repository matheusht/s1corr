import importlib

import importlib.util
import os
_SOL_PATH = os.path.join(os.getcwd(), "submission.py")
if not os.path.exists(_SOL_PATH):
    _SOL_PATH = os.path.join(os.getcwd(), "sol.py")
_SPEC = importlib.util.spec_from_file_location("submission", _SOL_PATH)
s = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(s)

g = s.AllocationGovernor(4, 5)
assert g.reserve("core", 1) is True
assert g.reserve("edge", 2) is True
assert g.reserve("batch", 2) is False
assert g.release("edge", 2) is True
assert g.reserve("batch", 2) is True
assert g.release("batch", 3) is False
assert g.release("core", 1) is True
assert g.release("batch", 2) is True

q = s.AllocationGovernor(4, 2)
assert q.reserve("core", 3) is False
assert q.reserve("core", 2) is True

print("functional tests passed")
