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
sm = m.SessionManager(30)
t1 = sm.create("alice", 100)
check("token is str", isinstance(t1, str))
check("validate interior", sm.validate(t1, 110) == "alice")
check("validate at creation", sm.validate(t1, 100) == "alice")
check("validate before creation", sm.validate(t1, 90) is None)
check("validate well past ttl", sm.validate(t1, 500) is None)
check("forged token none", sm.validate("nope", 110) is None)
check("garbage token none", sm.validate("tok999", 110) is None)

t2 = sm.create("bob", 100)
check("distinct tokens", t1 != t2)
check("independent users", sm.validate(t2, 110) == "bob")
check("revoke ok", sm.revoke(t2) is True)
check("revoked none", sm.validate(t2, 110) is None)
check("revoke unknown", sm.revoke("nope") is False)
check("other session unaffected", sm.validate(t1, 110) == "alice")

sm2 = m.SessionManager(10)
t3 = sm2.create("carol", 0)
check("short ttl interior", sm2.validate(t3, 7) == "carol")
check("short ttl past", sm2.validate(t3, 20) is None)
check("validate none for empty string", sm.validate("", 110) is None)
t5 = sm.create("eve", 100)
check("three tokens distinct", len({t1, t2, t5}) == 3)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
