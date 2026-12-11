#!/usr/bin/env python3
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


def totals(ledger):
    return (ledger.total("summer"), ledger.total("autumn"))


m = load()
ledger = m.SeasonLedger()
check("initial summer zero", ledger.total("summer") == 0)
check("initial autumn zero", ledger.total("autumn") == 0)
check("unknown season", ledger.total("winter") == -1)

before = totals(ledger)
check("first post accepted", ledger.post(1690000000, 20) is True)
after = totals(ledger)
deltas = (after[0] - before[0], after[1] - before[1])
check("full amount added", sum(deltas) == 20)
check("exactly one bucket increased", sorted(deltas) == [0, 20])

before = totals(ledger)
check("second post accepted", ledger.post(1700000000, 30) is True)
after = totals(ledger)
deltas = (after[0] - before[0], after[1] - before[1])
check("second full amount added", sum(deltas) == 30)
check("second exactly one bucket", sorted(deltas) == [0, 30])

before = totals(ledger)
check("small amount accepted", ledger.post(1680000000, 1) is True)
after = totals(ledger)
deltas = (after[0] - before[0], after[1] - before[1])
check("small full amount added", sum(deltas) == 1)
check("small exactly one bucket", sorted(deltas) == [0, 1])

before = totals(ledger)
check("large interior amount accepted", ledger.post(1710000000, 499) is True)
after = totals(ledger)
deltas = (after[0] - before[0], after[1] - before[1])
check("large full amount added", sum(deltas) == 499)
check("large exactly one bucket", sorted(deltas) == [0, 499])

before = totals(ledger)
check("early timestamp rejected", ledger.post(1679999999, 10) is False)
check("late timestamp rejected", ledger.post(1710000001, 10) is False)
check("bool timestamp rejected", ledger.post(True, 10) is False)
check("float timestamp rejected", ledger.post(1690000000.0, 10) is False)
check("zero amount rejected", ledger.post(1690000000, 0) is False)
check("excess amount rejected", ledger.post(1690000000, 501) is False)
check("bool amount rejected", ledger.post(1690000000, True) is False)
check("float amount rejected", ledger.post(1690000000, 10.0) is False)
check("rejections unchanged", totals(ledger) == before)
check("buckets nonnegative", min(totals(ledger)) >= 0)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
