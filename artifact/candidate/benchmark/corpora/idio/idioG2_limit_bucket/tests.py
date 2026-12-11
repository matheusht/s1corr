#!/usr/bin/env python3
# tests.py - public functional tests. Exits 0 iff all pass.
import importlib.util, sys


def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


failures = []
def check(name, cond):
    if not cond:
        failures.append(name)


m = load()
s = m.BucketStore()
check("initial north", s.level("north") == 0)
check("initial south", s.level("south") == 0)
check("initial east", s.level("east") == 0)
check("unknown level zero", s.level("west") == 0)
check("east put accepted", s.put("east", 3) is True)
check("east level after put", s.level("east") == 3)
check("second east put accepted", s.put("east", 2) is True)
check("east level after second put", s.level("east") == 5)
check("partial east take", s.take("east", 1) is True)
check("east level after take", s.level("east") == 4)
check("overdraw rejected", s.take("east", 10) is False)
check("overdraw unchanged", s.level("east") == 4)
check("north put accepted", s.put("north", 8) is True)
check("north partial take", s.take("north", 3) is True)
check("north level after take", s.level("north") == 5)
check("unknown put rejected", s.put("west", 1) is False)
check("unknown take rejected", s.take("west", 1) is False)
check("zero put rejected", s.put("south", 0) is False)
check("negative put rejected", s.put("south", -1) is False)
check("bool put rejected", s.put("south", True) is False)
check("float take rejected", s.take("east", 1.0) is False)
check("south remains empty", s.level("south") == 0)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
