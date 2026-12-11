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
s = m.JobScheduler()
check("initial size zero", s.size() == 0)
check("empty dispatch none", s.dispatch() is None)
check("add accepted", s.add("job-a", 1) is True)
check("size one", s.size() == 1)
check("dispatch returns job", s.dispatch() == "job-a")
check("size zero after", s.size() == 0)
check("dispatch none after drain", s.dispatch() is None)
check("empty job rejected", s.add("", 1) is False)
check("long job rejected", s.add("x" * 13, 1) is False)
check("max length accepted", s.add("y" * 12, 2) is True)
check("band zero rejected", s.add("job-b", 0) is False)
check("band string rejected", s.add("job-c", "1") is False)
check("band bool rejected", s.add("job-d", True) is False)
check("band none rejected", s.add("job-e", None) is False)
check("non string job rejected", s.add(7, 1) is False)
check("rejected ops no growth", s.size() == 1)

s2 = m.JobScheduler()
check("add band 3 accepted", s2.add("job-x", 3) is True)
check("add band 1 accepted", s2.add("job-y", 1) is True)
check("size two", s2.size() == 2)
check("re-add after drain ok", s2.dispatch() is not None)
check("size one after drain", s2.size() == 1)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
