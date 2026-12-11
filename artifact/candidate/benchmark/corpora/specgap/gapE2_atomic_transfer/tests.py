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
l = m.Ledger()
l.open_account("a", 100)
l.open_account("b", 0)
check("initial a", l.balance("a") == 100)
check("initial b", l.balance("b") == 0)
check("transfer ok", l.transfer("a", "b", 40) is True)
check("a debited", l.balance("a") == 60)
check("b credited", l.balance("b") == 40)
check("overdraw rejected", l.transfer("a", "b", 61) is False)
check("zero rejected", l.transfer("a", "b", 0) is False)
check("negative rejected", l.transfer("a", "b", -5) is False)
check("missing src rejected", l.transfer("zz", "b", 10) is False)
check("missing dst rejected", l.transfer("a", "zz", 10) is False)
l2 = m.Ledger()
l2.open_account("x", 20)
l2.open_account("y", 20)
check("exact drain ok", l2.transfer("x", "y", 20) is True)
check("x drained", l2.balance("x") == 0)
check("y topped", l2.balance("y") == 40)
check("small transfer ok", l2.transfer("y", "x", 5) is True)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
