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
a = m.Auction()
check("initial high bid", a.high_bid() == 0)
check("below opening rejected", a.place_bid(99) is False)
check("still no bid", a.high_bid() == 0)
check("zero rejected", a.place_bid(0) is False)
check("negative rejected", a.place_bid(-10) is False)
check("opening accepted", a.place_bid(100) is True)
check("opening recorded", a.high_bid() == 100)
check("equal rejected", a.place_bid(100) is False)
check("lower rejected", a.place_bid(90) is False)
check("high unchanged", a.high_bid() == 100)
check("higher accepted", a.place_bid(150) is True)
check("higher recorded", a.high_bid() == 150)

a2 = m.Auction()
check("ceiling accepted", a2.place_bid(1000) is True and a2.high_bid() == 1000)
check("above ceiling rejected", a2.place_bid(1001) is False)
check("ceiling unchanged", a2.high_bid() == 1000)

a3 = m.Auction()
check("ladder first", a3.place_bid(200) is True)
check("ladder second", a3.place_bid(999) is True)
check("ladder regressive rejected", a3.place_bid(998) is False)
check("ladder final", a3.high_bid() == 999)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
