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
p = m.PaymentPurse()
check("empty", p.balance() == 0)
check("credit ok", p.credit(100) is True)
check("balance 100", p.balance() == 100)
check("debit ok", p.debit(40) is True)
check("balance 60", p.balance() == 60)
check("overdebit rejected", p.debit(61) is False)
check("overdebit balance unchanged", p.balance() == 60)
check("zero credit rejected", p.credit(0) is False)
check("negative credit rejected", p.credit(-5) is False)
check("zero debit rejected", p.debit(0) is False)
check("negative debit rejected", p.debit(-5) is False)

p2 = m.PaymentPurse()
check("credit to cap", p2.credit(600) is True and p2.balance() == 600)
check("over cap rejected", p2.credit(1) is False)
check("cap unchanged after reject", p2.balance() == 600)
check("full debit", p2.debit(600) is True and p2.balance() == 0)

p3 = m.PaymentPurse()
check("split credits", p3.credit(250) is True and p3.credit(350) is True)
check("at cap", p3.balance() == 600)
check("at cap big reject", p3.credit(30) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
