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
check("initial alpha", l.balance("alpha") == 100)
check("initial beta", l.balance("beta") == 100)
check("initial gamma", l.balance("gamma") == 100)
check("unknown balance zero", l.balance("bogus") == 0)
check("post accepted", l.post("alpha", "beta", 40, 40) is True)
check("source debited", l.balance("alpha") == 60)
check("destination credited", l.balance("beta") == 140)
check("overdraft rejected", l.post("alpha", "gamma", 61, 61) is False)
check("overdraft source unchanged", l.balance("alpha") == 60)
check("overdraft destination unchanged", l.balance("gamma") == 100)
check("same account rejected", l.post("beta", "beta", 5, 5) is False)
check("zero debit rejected", l.post("alpha", "beta", 0, 1) is False)
check("zero credit rejected", l.post("alpha", "beta", 1, 0) is False)
check("negative debit rejected", l.post("alpha", "beta", -1, 1) is False)
check("invalid source rejected", l.post("bogus", "beta", 1, 1) is False)
check("invalid destination rejected", l.post("alpha", "bogus", 1, 1) is False)
check("exact balance post", l.post("alpha", "gamma", 60, 60) is True)
check("exact source empty", l.balance("alpha") == 0)
check("exact destination credited", l.balance("gamma") == 160)

l2 = m.Ledger()
check("bool debit rejected", l2.post("alpha", "beta", True, True) is False)
check("float credit rejected", l2.post("alpha", "beta", 1, 1.0) is False)
check("failed posting unchanged source", l2.balance("alpha") == 100)
check("failed posting unchanged destination", l2.balance("beta") == 100)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
