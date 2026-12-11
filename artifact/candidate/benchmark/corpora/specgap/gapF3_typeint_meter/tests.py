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
r = m.MeterRegister()
check("initial reading", r.reading() == 0)
check("zero rejected", r.submit(0) is False)
check("negative rejected", r.submit(-1) is False)
check("first positive accepted", r.submit(250) is True)
check("first reading stored", r.reading() == 250)
check("equal accepted", r.submit(250) is True)
check("equal reading retained", r.reading() == 250)
check("higher accepted", r.submit(500) is True)
check("higher stored", r.reading() == 500)
check("lower rejected", r.submit(499) is False)
check("reading unchanged after lower", r.reading() == 500)

r2 = m.MeterRegister()
check("limit accepted", r2.submit(9999) is True and r2.reading() == 9999)
check("above limit rejected", r2.submit(10000) is False)
check("limit unchanged", r2.reading() == 9999)

r3 = m.MeterRegister()
check("small first", r3.submit(10) is True)
check("repeat equal small", r3.submit(10) is True)
check("regressive small rejected", r3.submit(9) is False)
check("small final", r3.reading() == 10)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
