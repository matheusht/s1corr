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
ledger = m.ClubLedger()
check("unknown balance", ledger.balance("nobody") == -1)
check("empty member rejected", ledger.enroll("", 1600000000, 100) is False)
check("long member rejected", ledger.enroll("m" * 11, 1600000000, 100) is False)
check("bool joined rejected", ledger.enroll("boolj", True, 100) is False)
check("float joined rejected", ledger.enroll("floatj", 1600000000.0, 100) is False)
check("early joined rejected", ledger.enroll("early", 1599999999, 100) is False)
check("late joined rejected", ledger.enroll("late", 1750000001, 100) is False)
check("negative credits rejected", ledger.enroll("neg", 1600000000, -1) is False)
check("excess credits rejected", ledger.enroll("rich", 1600000000, 501) is False)
check("bool credits rejected", ledger.enroll("boolc", 1600000000, True) is False)

check("legacy enrollment", ledger.enroll("kim", 1600000000, 100) is True)
check("modern enrollment", ledger.enroll("neo", 1700000000, 100) is True)
check("duplicate enrollment", ledger.enroll("kim", 1600000001, 100) is False)
check("legacy initial balance", ledger.balance("kim") == 100)
check("modern initial balance", ledger.balance("neo") == 100)

before = ledger.balance("kim")
price1 = ledger.renew("kim", 2)
check("renewal integer", type(price1) is int)
check("renewal nonnegative", price1 >= 0)
check("renewal capped", price1 <= 20 + 5 * 2)
check("renewal deducted exactly", ledger.balance("kim") == before - price1)

before = ledger.balance("neo")
price2 = ledger.renew("neo", 3)
check("modern renewal integer", type(price2) is int)
check("modern renewal nonnegative", price2 >= 0)
check("modern renewal capped", price2 <= 20 + 5 * 3)
check("modern renewal deducted", ledger.balance("neo") == before - price2)

before_kim = ledger.balance("kim")
before_neo = ledger.balance("neo")
check("unknown renewal rejected", ledger.renew("nobody", 1) == -1)
check("zero months rejected", ledger.renew("kim", 0) == -1)
check("too many months rejected", ledger.renew("kim", 25) == -1)
check("bool months rejected", ledger.renew("kim", True) == -1)
check("float months rejected", ledger.renew("kim", 1.0) == -1)
check("invalid renewal unchanged legacy", ledger.balance("kim") == before_kim)
check("invalid renewal unchanged modern", ledger.balance("neo") == before_neo)

check("low enrollment", ledger.enroll("low", 1700000000, 1) is True)
check("insufficient renewal rejected", ledger.renew("low", 24) == -1)
check("insufficient balance unchanged", ledger.balance("low") == 1)
check("zero balance enrollment", ledger.enroll("zero", 1600000000, 0) is True)
check("zero balance renewal rejected", ledger.renew("zero", 1) == -1)
check("zero balance unchanged", ledger.balance("zero") == 0)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
