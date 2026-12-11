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
nets, fees = m.apply_fees([100, 200, 300], 250)
check("net 100", nets[0] == 98)
check("net 200", nets[1] == 195)
check("net 300", nets[2] == 293)
check("fees", fees == 2 + 5 + 7)
check("conserved", sum(nets) + fees == 600)
nets, fees = m.apply_fees([10, 20], 0)
check("zero rate", nets == [10, 20] and fees == 0)
nets, fees = m.apply_fees([50, 60, 70], 100)
check("low rate conservation", sum(nets) + fees == 180)
check("nonneg", all(x >= 0 for x in nets) and fees >= 0)
nets, fees = m.apply_fees([1000], 10000)
check("full fee", nets == [0] and fees == 1000)
nets, fees = m.apply_fees([7, 19, 41], 333)
check("odd amounts conserved", sum(nets) + fees == 67)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
