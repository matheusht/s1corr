#!/usr/bin/env python3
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
l = m.CreditLedger()
check("initial alpha", l.balance("alpha") == 100)
check("initial beta", l.balance("beta") == 100)
check("initial gamma", l.balance("gamma") == 100)
check("initial ops", l.balance("ops_credit") == 25)
check("initial legacy", l.balance("legacy_credit") == 25)
check("initial reserve", l.balance("reserve_credit") == 25)
check("unknown balance zero", l.balance("bogus") == 0)
check("post accepted", l.post("alpha", "beta", 40) is True)
check("source debited", l.balance("alpha") == 60)
check("destination credited", l.balance("beta") == 140)
check("customer overdraft rejected", l.post("alpha", "gamma", 61) is False)
check("overdraft source unchanged", l.balance("alpha") == 60)
check("overdraft destination unchanged", l.balance("gamma") == 100)
check("same account rejected", l.post("beta", "beta", 4) is False)
check("zero amount rejected", l.post("alpha", "beta", 0) is False)
check("negative amount rejected", l.post("alpha", "beta", -1) is False)
check("bool amount rejected", l.post("alpha", "beta", True) is False)
check("float amount rejected", l.post("alpha", "beta", 1.0) is False)
check("invalid source rejected", l.post("bogus", "beta", 1) is False)
check("invalid destination rejected", l.post("alpha", "bogus", 1) is False)
check("failed posting unchanged", l.balance("alpha") == 60)
check("exact customer post", l.post("alpha", "gamma", 60) is True)
check("exact customer empty", l.balance("alpha") == 0)
check("exact customer destination", l.balance("gamma") == 160)
check("internal ordinary post", l.post("ops_credit", "beta", 10) is True)
check("internal source debited", l.balance("ops_credit") == 15)
check("internal destination credited", l.balance("beta") == 150)

l2 = m.CreditLedger()
check("reserve ordinary post", l2.post("reserve_credit", "alpha", 20) is True)
check("reserve source debited", l2.balance("reserve_credit") == 5)
check("reserve destination credited", l2.balance("alpha") == 120)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
