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
g = m.TokenGate()
check("initial use count", g.uses() == 0)
check("first alpha accepted", g.use("alpha") is True)
check("use count after alpha", g.uses() == 1)
check("first unknown rejected", g.use("omega") is False)
check("first empty rejected", g.use("") is False)
check("first none rejected", g.use(None) is False)
check("first integer rejected", g.use(7) is False)
check("all calls counted", g.uses() == 5)

g2 = m.TokenGate()
check("first bravo accepted", g2.use("bravo") is True)
check("separate gate count", g2.uses() == 1)

g3 = m.TokenGate()
check("first charlie accepted", g3.use("charlie") is True)

g4 = m.TokenGate()
check("case mismatch rejected", g4.use("ALPHA") is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
