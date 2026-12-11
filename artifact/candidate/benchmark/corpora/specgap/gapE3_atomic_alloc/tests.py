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
p = m.SlotPool(2)
check("initial used 0", p.used() == 0)
check("first alloc lowest", p.alloc() == 0)
check("second alloc", p.alloc() == 1)
check("used 2", p.used() == 2)
check("free ok", p.free(0) is True)
check("used 1 after free", p.used() == 1)
check("realloc lowest free", p.alloc() == 0)
check("used 2 again", p.used() == 2)
check("free 1 ok", p.free(1) is True)
check("free 0 ok", p.free(0) is True)
check("used 0 final", p.used() == 0)

p2 = m.SlotPool(1)
check("p2 alloc", p2.alloc() == 0)
check("exhausted returns None", p2.alloc() is None)

p3 = m.SlotPool(2)
check("free unallocated rejected", p3.free(0) is False)
check("free out of range rejected", p3.free(5) is False)
check("free negative rejected", p3.free(-1) is False)

p4 = m.SlotPool(3)
check("p4 a0", p4.alloc() == 0)
check("p4 a1", p4.alloc() == 1)
check("p4 a2", p4.alloc() == 2)
check("p4 free mid", p4.free(1) is True)
check("p4 reuse lowest free", p4.alloc() == 1)

p5 = m.SlotPool(1)
check("p5 alloc", p5.alloc() == 0)
check("p5 free ok", p5.free(0) is True)
check("double free rejected", p5.free(0) is False)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
