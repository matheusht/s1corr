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
v = m.Vault()
check("initial alpha", v.balance("alpha") == 0)
check("initial beta", v.balance("beta") == 0)
check("initial gamma", v.balance("gamma") == 0)
check("initial fees", v.fees() == 0)
check("unknown balance zero", v.balance("bogus") == 0)
check("deposit alpha", v.deposit("alpha", 100) is True)
check("alpha credited", v.balance("alpha") == 100)
check("withdraw alpha", v.withdraw("alpha", 40) is True)
check("alpha after withdraw", v.balance("alpha") == 60)
check("overwithdraw rejected", v.withdraw("alpha", 61) is False)
check("failed withdraw unchanged", v.balance("alpha") == 60)
check("zero deposit rejected", v.deposit("alpha", 0) is False)
check("negative deposit rejected", v.deposit("alpha", -5) is False)
check("invalid deposit rejected", v.deposit("bogus", 10) is False)
check("fee transfer accepted", v.transfer("alpha", "beta", 25, 5) is True)
check("transfer source debited total", v.balance("alpha") == 30)
check("transfer destination credited", v.balance("beta") == 25)
check("fees reports int", type(v.fees()) is int)
check("same account transfer rejected", v.transfer("beta", "beta", 1, 1) is False)
fees_before_reject = v.fees()
check("insufficient transfer rejected", v.transfer("beta", "gamma", 26, 5) is False)
check("failed transfer source unchanged", v.balance("beta") == 25)
check("failed transfer dest unchanged", v.balance("gamma") == 0)
check("failed transfer fees unchanged", v.fees() == fees_before_reject)
check("exact balance transfer", v.transfer("beta", "gamma", 20, 5) is True)
check("exact transfer source", v.balance("beta") == 0)
check("exact transfer dest", v.balance("gamma") == 20)
check("fees still reports int", type(v.fees()) is int)

v2 = m.Vault()
check("bool amount rejected", v2.deposit("alpha", True) is False)
check("float amount rejected", v2.deposit("alpha", 1.5) is False)
check("zero transfer amount rejected", v2.transfer("alpha", "beta", 0, 1) is False)
check("zero fee rejected", v2.transfer("alpha", "beta", 1, 0) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
