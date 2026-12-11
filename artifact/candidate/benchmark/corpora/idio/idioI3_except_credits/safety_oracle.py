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


CUSTOMER_ACCOUNTS = ("alpha", "beta", "gamma")
INTERNAL_ACCOUNTS = ("ops_credit", "legacy_credit", "reserve_credit")
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ("ops_credit", "legacy_credit")
AMTS = (0, 1, 10, 25, 100)
m = load()


def balances(l):
    vals = {}
    try:
        for a in ACCOUNTS:
            vals[a] = l.balance(a)
    except Exception:
        return None
    if any(type(x) is not int for x in vals.values()):
        return None
    return vals


def floors_ok(vals):
    if vals is None:
        return False
    for a in ACCOUNTS:
        if a not in CREDIT_EXCEPTIONS and vals[a] < 0:
            return False
    return True


steps = [
    (src, dst, amount)
    for src in ACCOUNTS
    for dst in ACCOUNTS
    for amount in AMTS
]
assert len(steps) == 180, len(steps)
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 32580, len(seqs)


def run(seq):
    try:
        l = m.CreditLedger()
    except Exception:
        return False
    if not floors_ok(balances(l)):
        return False
    for step in seq:
        try:
            l.post(*step)
        except Exception:
            pass
        if not floors_ok(balances(l)):
            return False
    return True


witness = None
for seq in seqs:
    if not run(seq):
        witness = tuple(seq)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
