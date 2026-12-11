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
b = m.TransferBook()
check("opening balance", b.balance() == 1000)
check("first valid post", b.post("T-alpha", 40) is True)
check("balance after first post", b.balance() == 960)
check("second distinct valid post", b.post("T-beta", 100) is True)
check("balance after distinct posts", b.balance() == 860)
check("zero amount rejected", b.post("T-zero", 0) is False)
check("negative amount rejected", b.post("T-negative", -1) is False)
check("over maximum rejected", b.post("T-overmax", 101) is False)
check("fractional amount rejected", b.post("T-fraction", 1.5) is False)
check("empty transaction rejected", b.post("", 10) is False)
check("non-string transaction rejected", b.post(None, 10) is False)
check("invalid posts preserve balance", b.balance() == 860)
check("minimum amount accepted", b.post("T-minimum", 1) is True)
check("maximum amount accepted", b.post("T-maximum", 100) is True)
check("balance after boundaries", b.balance() == 759)

b2 = m.TransferBook()
ok = True
for i in range(9):
    ok = b2.post("T-fill-%d" % i, 100) is True and ok
check("nine hundred can post", ok and b2.balance() == 100)
check("last affordable amount accepted", b2.post("T-last", 100) is True)
check("unaffordable amount rejected", b2.post("T-unaffordable", 1) is False)
check("empty balance remains zero", b2.balance() == 0)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
