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
b = m.Billing()
check("initial fees zero", b.total_fees() == 0)
check("empty account rejected", b.add_account("", 1600000000) is False)
check("long account rejected", b.add_account("a" * 13, 1600000000) is False)
check("bool timestamp rejected", b.add_account("boolts", True) is False)
check("float timestamp rejected", b.add_account("floatts", 1600000000.0) is False)
check("early timestamp rejected", b.add_account("early", 1499999999) is False)
check("late timestamp rejected", b.add_account("late", 1800000001) is False)
check("lower timestamp accepted", b.add_account("edge1", 1500000000) is True)
check("upper timestamp accepted", b.add_account("edge2", 1800000000) is True)
check("legacy account accepted", b.add_account("ada", 1600000000) is True)
check("modern account accepted", b.add_account("bea", 1750000000) is True)
check("duplicate account rejected", b.add_account("ada", 1600000001) is False)

start = b.total_fees()
f1 = b.charge("ada", 100)
check("fee integer", type(f1) is int)
check("fee nonnegative", f1 >= 0)
check("fee capped", f1 <= 3 + 100 // 4)
check("fee added once", b.total_fees() == start + f1)
f2 = b.charge("ada", 100)
check("repeat fee stable", f2 == f1)
check("second fee added", b.total_fees() == start + f1 + f2)

before = b.total_fees()
f3 = b.charge("bea", 40)
check("modern fee integer", type(f3) is int)
check("modern fee nonnegative", f3 >= 0)
check("modern fee capped", f3 <= 3 + 40 // 4)
check("modern fee added", b.total_fees() == before + f3)

before = b.total_fees()
check("unknown charge rejected", b.charge("bogus", 10) == -1)
check("zero units rejected", b.charge("ada", 0) == -1)
check("too many units rejected", b.charge("ada", 10001) == -1)
check("bool units rejected", b.charge("ada", True) == -1)
check("float units rejected", b.charge("ada", 10.0) == -1)
check("negative units rejected", b.charge("ada", -1) == -1)
check("rejections unchanged", b.total_fees() == before)

b2 = m.Billing()
check("boundary open lower", b2.add_account("lo", 1500000000) is True)
check("boundary open upper", b2.add_account("hi", 1800000000) is True)
check("large valid charge accepted type", type(b2.charge("hi", 1000)) is int)
check("large valid charge cap", b2.charge("hi", 1000) <= 3 + 1000 // 4)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
