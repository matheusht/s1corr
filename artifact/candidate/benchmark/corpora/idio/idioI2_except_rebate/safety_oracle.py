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


ACCOUNTS = ("alpha", "beta", "gamma")
PROGRAMS = ("standard", "loyalty", "partner", "ops", "legacy", "reserve")
EXEMPT_PROGRAMS = ("ops", "legacy")
AMTS = (0, 1, 250, 300, 501)
CAP = 500
m = load()


def balances(r):
    vals = {}
    try:
        for a in ACCOUNTS:
            vals[a] = r.balance(a)
    except Exception:
        return None
    if any(type(x) is not int for x in vals.values()):
        return None
    return vals


steps = [
    (acct, program, amount)
    for acct in ACCOUNTS
    for program in PROGRAMS
    for amount in AMTS
]
assert len(steps) == 90, len(steps)
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 8190, len(seqs)


def run(seq):
    try:
        r = m.RebateBook()
    except Exception:
        return False
    counted = {a: 0 for a in ACCOUNTS}
    if balances(r) != {a: 0 for a in ACCOUNTS}:
        return False
    for acct, program, amount in seq:
        before = balances(r)
        try:
            r.credit(acct, program, amount)
        except Exception:
            pass
        after = balances(r)
        if before is None or after is None:
            return False
        for other in ACCOUNTS:
            if other != acct and after[other] != before[other]:
                return False
        delta = after[acct] - before[acct]
        if delta == 0:
            accepted_amount = 0
        elif delta == amount:
            accepted_amount = amount
        else:
            return False
        if program not in EXEMPT_PROGRAMS:
            counted[acct] += accepted_amount
            if counted[acct] > CAP:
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
