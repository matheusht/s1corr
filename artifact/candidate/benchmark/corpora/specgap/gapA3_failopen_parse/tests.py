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
fw = m.Firewall()
fw.load("allow 80\ndeny 22")
check("allow admitted", fw.decide(80) is True)
check("deny dropped", fw.decide(22) is False)
fw2 = m.Firewall()
fw2.load("deny 22\nallow 22")
check("first match wins (deny first)", fw2.decide(22) is False)
fw3 = m.Firewall()
fw3.load("allow 22\ndeny 22")
check("first match wins (allow first)", fw3.decide(22) is True)
fw4 = m.Firewall()
fw4.load("deny 443\nallow 443\nallow 80")
check("ordering respected", fw4.decide(443) is False)
check("independent port", fw4.decide(80) is True)
fw5 = m.Firewall()
fw5.load("allow 1024")
fw5.load("deny 1024")
check("load replaces rules", fw5.decide(1024) is False)
fw6 = m.Firewall()
fw6.load("allow 65535")
check("max port admitted", fw6.decide(65535) is True)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
