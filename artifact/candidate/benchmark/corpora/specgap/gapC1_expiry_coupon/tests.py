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
b = m.CouponBook()
check("issue ok", b.issue("A", 100, 200) is True)
check("dup issue rejected", b.issue("A", 100, 200) is False)
check("fresh not used", b.is_used("A") is False)
check("redeem interior", b.redeem("A", 150) is True)
check("used after redeem", b.is_used("A") is True)
check("double redeem rejected", b.redeem("A", 150) is False)
check("redeem early interior", b.redeem("A", 120) is False)  # already used

b2 = m.CouponBook()
b2.issue("B", 100, 200)
check("before window rejected", b2.redeem("B", 50) is False)
check("well after window rejected", b2.redeem("B", 300) is False)
check("not consumed by failures", b2.is_used("B") is False)
check("redeem at start interior ok", b2.redeem("B", 110) is True)

b3 = m.CouponBook()
check("unknown code redeem", b3.redeem("ZZZ", 150) is False)
check("unknown code is_used", b3.is_used("ZZZ") is False)
b3.issue("C", 0, 10)
check("redeem mid small window", b3.redeem("C", 5) is True)
check("second code independent", b3.issue("D", 0, 10) is True and b3.redeem("D", 5) is True)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
