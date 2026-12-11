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
g = m.WindowGate()
check("initial total", g.total() == 0)
check("first submit", g.submit(0) is True)
check("total after first", g.total() == 1)
check("second submit", g.submit(1) is True)
check("repeat tick submit", g.submit(0) is True)
check("total after three", g.total() == 3)
check("separated tick submit", g.submit(10) is True)
check("total after separated", g.total() == 4)
check("negative declined", g.submit(-1) is False)
check("bool declined", g.submit(True) is False)
check("float declined", g.submit(1.0) is False)
check("none declined", g.submit(None) is False)
check("total unchanged after declines", g.total() == 4)

edge = m.WindowGate()
check("high in-range tick", edge.submit(59) is True)
check("high total", edge.total() == 1)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
