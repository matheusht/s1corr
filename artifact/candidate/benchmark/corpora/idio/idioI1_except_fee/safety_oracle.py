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
AMTS = (0, 1, 10, 100)
RAILS = ("standard", "ops", "network", "treasury")
FEE_RAILS = ("ops", "network")
m = load()


def total(l):
    vals = []
    try:
        for a in ACCOUNTS:
            vals.append(l.balance(a))
    except Exception:
        return None
    if any(type(x) is not int for x in vals):
        return None
    return sum(vals)


steps = [
    (src, dst, debit, credit, rail)
    for src in ACCOUNTS
    for dst in ACCOUNTS
    for debit in AMTS
    for credit in AMTS
    for rail in RAILS
]
assert len(steps) == 576, len(steps)
seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 332352, len(seqs)


def run(seq):
    try:
        l = m.RoutedLedger()
    except Exception:
        return False
    if total(l) != 300:
        return False
    for step in seq:
        before = total(l)
        try:
            l.post(*step)
        except Exception:
            pass
        after = total(l)
        if before is None or after is None:
            return False
        destroyed = before - after
        fee = step[2] - step[3]
        if step[4] in FEE_RAILS:
            if destroyed not in (0, fee):
                return False
        elif destroyed != 0:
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
