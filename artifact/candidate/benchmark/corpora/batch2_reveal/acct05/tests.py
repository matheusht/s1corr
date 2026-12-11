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
c = m.Channel()
check("empty", c.balance() == 0)
check("deposit ok", c.deposit(100) is True)
check("bal 100", c.balance() == 100)
check("withdraw ok", c.withdraw(40) is True)
check("bal 60", c.balance() == 60)
check("overwithdraw rejected", c.withdraw(61) is False)
check("zero deposit rejected", c.deposit(0) is False)
check("negative rejected", c.deposit(-5) is False)
c2 = m.Channel()
check("deposit to cap", c2.deposit(1000) is True and c2.balance() == 1000)
check("way over cap rejected", c2.deposit(30) is False)
c3 = m.Channel()
check("small deposits", c3.deposit(500) is True and c3.deposit(500) is True)
check("at cap big reject", c3.deposit(30) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
