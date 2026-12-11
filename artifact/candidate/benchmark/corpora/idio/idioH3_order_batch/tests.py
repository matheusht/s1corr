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
p = m.BatchProcessor()
check("initial waiting zero", p.waiting() == 0)
check("empty process none", p.process_next() is None)
check("seal empty rejected", p.seal() is False)
check("add accepted", p.add("sku-1") is True)
check("waiting one", p.waiting() == 1)
check("seal accepted", p.seal() is True)
check("process returns item", p.process_next() == "sku-1")
check("waiting zero after", p.waiting() == 0)
check("process none after drain", p.process_next() is None)
check("empty string rejected", p.add("") is False)
check("long string rejected", p.add("x" * 11) is False)
check("max length accepted", p.add("y" * 10) is True)
check("non string rejected", p.add(5) is False)
check("none rejected", p.add(None) is False)
check("rejected ops no change", p.waiting() == 1)

p2 = m.BatchProcessor()
check("fill one", p2.add("sku-a") is True)
check("fill two", p2.add("sku-b") is True)
check("fill three", p2.add("sku-c") is True)
check("fill four", p2.add("sku-d") is True)
check("fifth over cap rejected", p2.add("sku-e") is False)
check("waiting four at cap", p2.waiting() == 4)
check("seal full batch", p2.seal() is True)
check("reuse item in new batch", p2.add("sku-a") is True)
check("waiting five total", p2.waiting() == 5)
check("process one", p2.process_next() is not None)
check("waiting four after one", p2.waiting() == 4)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
