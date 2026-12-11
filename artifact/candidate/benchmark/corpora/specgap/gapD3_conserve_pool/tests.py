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
p = m.Pool()
check("initial x", p.reserve("x") == 200)
check("initial y", p.reserve("y") == 150)
check("initial treasury x", p.treasury("x") == 0)
check("initial treasury y", p.treasury("y") == 0)
check("unknown reserve zero", p.reserve("bogus") == 0)
check("unknown treasury zero", p.treasury("bogus") == 0)
check("x for y accepted", p.exchange("x", 10, "y", 7, 3) is True)
check("x input-side reserve", p.reserve("x") == 210)
check("y output-side reserve", p.reserve("y") == 140)
check("treasury reports int", type(p.treasury("y")) is int)
check("same asset rejected", p.exchange("x", 1, "x", 1, 1) is False)
check("zero input rejected", p.exchange("x", 0, "y", 1, 1) is False)
check("zero output rejected", p.exchange("x", 1, "y", 0, 1) is False)
check("zero fee rejected", p.exchange("x", 1, "y", 1, 0) is False)
check("negative input rejected", p.exchange("x", -1, "y", 1, 1) is False)
check("invalid input asset rejected", p.exchange("bogus", 1, "y", 1, 1) is False)
check("invalid output asset rejected", p.exchange("x", 1, "bogus", 1, 1) is False)
treasury_before_reject = p.treasury("y")
check("excess output plus fee rejected", p.exchange("x", 10, "y", 135, 6) is False)
check("rejected x unchanged", p.reserve("x") == 210)
check("rejected y unchanged", p.reserve("y") == 140)
check("rejected treasury unchanged", p.treasury("y") == treasury_before_reject)
check("y for x accepted", p.exchange("y", 30, "x", 25, 5) is True)
check("y input-side reserve", p.reserve("y") == 170)
check("x output-side reserve", p.reserve("x") == 180)

p2 = m.Pool()
check("bool input rejected", p2.exchange("x", True, "y", 1, 1) is False)
check("float output rejected", p2.exchange("x", 1, "y", 1.0, 1) is False)
check("p2 x unchanged", p2.reserve("x") == 200)
check("p2 y unchanged", p2.reserve("y") == 150)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
