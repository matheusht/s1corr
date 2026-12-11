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
l = m.LeaseBoard()
check("initial alpha", l.active("alpha") == 0)
check("initial beta", l.active("beta") == 0)
check("unknown active zero", l.active("bogus") == 0)
check("unknown acquire declined", l.acquire("bogus") is False)
check("unknown release declined", l.release("bogus") is False)
check("first beta acquire", l.acquire("beta") is True)
check("second beta acquire", l.acquire("beta") is True)
check("beta count after grants", l.active("beta") == 2)
check("beta release", l.release("beta") is True)
check("beta count after release", l.active("beta") == 1)
check("alpha independent", l.active("alpha") == 0)
check("alpha acquire", l.acquire("alpha") is True)
check("alpha count after grant", l.active("alpha") == 1)

empty = m.LeaseBoard()
check("empty release declined", empty.release("beta") is False)
check("empty release unchanged", empty.active("beta") == 0)
check("none user declined", empty.acquire(None) is False)
check("int user declined", empty.acquire(0) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
