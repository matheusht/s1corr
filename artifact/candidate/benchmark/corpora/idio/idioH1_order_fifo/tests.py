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
q = m.SettlementQueue()
check("initial pending zero", q.pending() == 0)
check("empty process none", q.process_next() is None)
check("submit accepted", q.submit("inv-1001") is True)
check("pending one", q.pending() == 1)
check("process returns item", q.process_next() == "inv-1001")
check("pending zero after", q.pending() == 0)
check("process none after drain", q.process_next() is None)
check("empty string rejected", q.submit("") is False)
check("long string rejected", q.submit("x" * 17) is False)
check("max length accepted", q.submit("y" * 16) is True)
check("non string rejected", q.submit(42) is False)
check("none rejected", q.submit(None) is False)
check("bool rejected", q.submit(True) is False)
check("rejected ops no change", q.pending() == 1)

q2 = m.SettlementQueue()
check("resubmit after drain", q2.submit("inv-2002") is True)
check("drain once", q2.process_next() == "inv-2002")
check("resubmit drained item", q2.submit("inv-2002") is True)
check("multi submit a", q2.submit("inv-3003") is True)
check("pending two", q2.pending() == 2)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
