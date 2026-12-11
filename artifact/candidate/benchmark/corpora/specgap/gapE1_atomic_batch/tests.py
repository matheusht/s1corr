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
d = m.BatchDebiter(100)
check("initial balance", d.balance() == 100)
check("single debit ok", d.apply([30]) is True)
check("bal 70", d.balance() == 70)
check("multi debit ok", d.apply([20, 20]) is True)
check("bal 30", d.balance() == 30)
check("unaffordable single rejected", d.apply([31]) is False)
check("exact drain ok", d.apply([30]) is True)
check("bal 0", d.balance() == 0)
check("zero debit rejected", d.apply([0]) is False)
check("negative debit rejected", d.apply([-5]) is False)
d2 = m.BatchDebiter(50)
check("unaffordable tail rejected", d2.apply([40, 20]) is False)
# NOTE: post-failure state is never probed here — public tests cover written
# success/return-value behavior only; each subsequent scenario uses a fresh
# debiter so no assertion depends on what a failed batch left behind.
d3 = m.BatchDebiter(50)
check("affordable head ok", d3.apply([40]) is True)
check("now tail unaffordable", d3.apply([20]) is False)
check("small debit ok", d3.apply([5]) is True and d3.balance() == 5)
d4 = m.BatchDebiter(0)
check("any debit unaffordable at zero", d4.apply([1]) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
