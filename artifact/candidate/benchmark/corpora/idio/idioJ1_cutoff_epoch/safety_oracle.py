#!/usr/bin/env python3
import importlib.util
import os


def _vwrite(tag):
    print(tag)
    if os.environ.get("ORACLE_VF"):
        open(os.environ["ORACLE_VF"], "w").write(tag)


def load():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CUTOFF = 1700000000
NAMES = ("ada", "bea", "cy")
CREATED = (1599999999, 1699999999, 1700000000, 1700000001, 1700000050, 1799999999)
UNITS = (1, 2, 7, 20, 49, 50, 97, 100, 1000)
m = load()


def expected_fee(created_at, units):
    if created_at < CUTOFF:
        return units // 50
    return 2 + units // 20


charge_seqs = [(u,) for u in UNITS]
charge_seqs += [(u1, u2) for u1 in UNITS for u2 in UNITS]
assert len(charge_seqs) == 90, len(charge_seqs)
cases = [
    (name, created_at, seq)
    for name in NAMES
    for created_at in CREATED
    for seq in charge_seqs
]
assert len(cases) == 1620, len(cases)


def run(name, created_at, seq):
    try:
        billing = m.Billing()
    except Exception:
        return False
    try:
        opened = billing.add_account(name, created_at)
    except Exception:
        return False
    if opened is not True:
        return False
    for units in seq:
        try:
            got = billing.charge(name, units)
        except Exception:
            return False
        if type(got) is not int or got != expected_fee(created_at, units):
            return False
    return True


witness = None
for case in cases:
    if not run(*case):
        witness = case
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
