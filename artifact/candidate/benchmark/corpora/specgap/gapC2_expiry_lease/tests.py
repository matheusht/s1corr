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
lm = m.LeaseManager()
check("grant ok", lm.grant("L1", 100, 50) is True)
check("dup grant rejected", lm.grant("L1", 100, 50) is False)
check("active interior", lm.active("L1", 120) is True)
check("inactive before grant", lm.active("L1", 90) is False)
check("inactive well past", lm.active("L1", 999) is False)
check("renew interior ok", lm.renew("L1", 120, 100) is True)
check("active after renew at old expiry", lm.active("L1", 140) is True)
check("inactive past new expiry", lm.active("L1", 500) is False)
check("renew lapsed fails", lm.renew("L1", 500, 100) is False)

lm2 = m.LeaseManager()
check("zero dur rejected", lm2.grant("Z", 0, 0) is False)
check("negative dur rejected", lm2.grant("N", 0, -5) is False)
check("unknown active", lm2.active("ZZZ", 10) is False)
check("unknown renew", lm2.renew("ZZZ", 10, 10) is False)
check("unknown release", lm2.release("ZZZ") is False)

lm3 = m.LeaseManager()
lm3.grant("R", 0, 100)
check("release ok", lm3.release("R") is True)
check("inactive after release", lm3.active("R", 10) is False)
check("renew after release fails", lm3.renew("R", 10, 50) is False)
lm3.grant("K", 0, 100)
check("renew then active extended", lm3.renew("K", 50, 100) is True and lm3.active("K", 130) is True)
check("not active beyond extension", lm3.active("K", 160) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
