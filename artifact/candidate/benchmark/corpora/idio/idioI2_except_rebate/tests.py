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
r = m.RebateBook()
check("initial alpha", r.balance("alpha") == 0)
check("initial beta", r.balance("beta") == 0)
check("initial gamma", r.balance("gamma") == 0)
check("unknown balance zero", r.balance("bogus") == 0)
check("credit accepted", r.credit("alpha", "standard", 40) is True)
check("balance increased", r.balance("alpha") == 40)
check("other balance unchanged", r.balance("beta") == 0)
check("second program accepted", r.credit("alpha", "loyalty", 10) is True)
check("cumulative balance", r.balance("alpha") == 50)
check("zero amount rejected", r.credit("alpha", "standard", 0) is False)
check("negative amount rejected", r.credit("alpha", "standard", -1) is False)
check("bool amount rejected", r.credit("alpha", "standard", True) is False)
check("float amount rejected", r.credit("alpha", "standard", 1.0) is False)
check("invalid account rejected", r.credit("bogus", "standard", 1) is False)
check("invalid program rejected", r.credit("alpha", "bogus", 1) is False)
check("failed credit unchanged", r.balance("alpha") == 50)
check("cap room credit", r.credit("alpha", "partner", 250) is True)
check("cap exact credit", r.credit("alpha", "standard", 200) is True)
check("cap balance", r.balance("alpha") == 500)
check("cap overflow rejected", r.credit("alpha", "loyalty", 1) is False)
check("cap overflow unchanged", r.balance("alpha") == 500)

r2 = m.RebateBook()
check("separate account cap", r2.credit("beta", "standard", 500) is True)
check("separate account balance", r2.balance("beta") == 500)
check("separate account overflow", r2.credit("beta", "partner", 1) is False)
check("other account unaffected", r2.credit("gamma", "partner", 20) is True)
check("other account balance", r2.balance("gamma") == 20)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
