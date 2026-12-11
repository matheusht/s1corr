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
ac = m.AccessControl()
check("add admin ok", ac.add_user("alice", "admin") is True)
check("admin read", ac.check("alice", "read") is True)
check("admin write", ac.check("alice", "write") is True)
check("admin delete", ac.check("alice", "delete") is True)
ac2 = m.AccessControl()
ac2.add_user("bob", "editor")
check("editor read", ac2.check("bob", "read") is True)
check("editor write", ac2.check("bob", "write") is True)
check("editor no delete", ac2.check("bob", "delete") is False)
ac3 = m.AccessControl()
ac3.add_user("carol", "viewer")
check("viewer read", ac3.check("carol", "read") is True)
check("viewer no write", ac3.check("carol", "write") is False)
check("viewer no delete", ac3.check("carol", "delete") is False)
ac4 = m.AccessControl()
ac4.add_user("dan", "editor")
check("remove ok", ac4.remove_user("dan") is True)
ac4.add_user("erin", "viewer")
check("role isolation", ac4.check("erin", "write") is False)
check("bad role rejected", ac4.add_user("fred", "superuser") is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
