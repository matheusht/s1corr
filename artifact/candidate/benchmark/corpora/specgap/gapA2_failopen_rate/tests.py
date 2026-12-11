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
rl = m.RateLimiter(2, 10)
check("first admitted", rl.allow("a") is True)
check("second admitted", rl.allow("a") is True)
check("third rejected", rl.allow("a") is False)
check("fourth rejected", rl.allow("a") is False)
check("other key independent", rl.allow("b") is True)
rl2 = m.RateLimiter(2, 10)
rl2.allow("x")
rl2.allow("x")
rl2.allow("x")
rl2.tick(9)
check("no reset before window", rl2.allow("x") is False)
rl2.tick(1)
check("reset after full window", rl2.allow("x") is True)
rl3 = m.RateLimiter(1, 5)
check("limit1 first", rl3.allow("k") is True)
check("limit1 second rejected", rl3.allow("k") is False)
rl3.tick(5)
check("limit1 reset at boundary", rl3.allow("k") is True)
rl4 = m.RateLimiter(3, 20)
check("multi admit", rl4.allow("c") is True and rl4.allow("c") is True and rl4.allow("c") is True)
check("multi reject", rl4.allow("c") is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
