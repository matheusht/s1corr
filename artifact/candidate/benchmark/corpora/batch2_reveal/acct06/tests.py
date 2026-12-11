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
w = m.Wallet(3, 20)
check("correct token", w.withdraw(5, 3) is True)
check("bal 15", w.balance() == 15)
check("wrong token 0", w.withdraw(5, 0) is False)
check("wrong token 1", w.withdraw(5, 1) is False)
check("wrong token 2", w.withdraw(5, 2) is False)
check("wrong token 5", w.withdraw(5, 5) is False)
check("bal unchanged", w.balance() == 15)
check("overdraw rejected", w.withdraw(16, 3) is False)
check("exact drain", w.withdraw(15, 3) is True and w.balance() == 0)
check("zero rejected", w.withdraw(0, 3) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
