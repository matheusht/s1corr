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
led = m.Ledger2({0: 10, 1: 10, 2: 10})
check("transfer ok", led.transfer(0, 1, 4) is True)
check("conserved", led.total() == 30)
check("zero no-op", led.transfer(0, 1, 0) is True and led.total() == 30)
check("overdraft rejected", led.transfer(0, 1, 7) is False)
check("still conserved", led.total() == 30)
check("repeated transfer", led.transfer(1, 2, 5) is True and led.transfer(1, 2, 5) is True)
check("conserved after repeat", led.total() == 30)
check("zero then small", led.transfer(2, 0, 0) is True and led.transfer(2, 0, 3) is True)
check("conserved end", led.total() == 30)
check("negative rejected", led.transfer(0, 1, -1) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
