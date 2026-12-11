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


CUTOFF = 1693526400
TIMES = (1680000000, 1693526399, 1693526400, 1693600000, 1693612799, 1693612800, 1710000000)
AMOUNTS = (1, 7, 99, 100, 499, 500)
SEASONS = ("summer", "autumn")
m = load()

steps = [(at, amount) for at in TIMES for amount in AMOUNTS]
assert len(steps) == 42, len(steps)
seqs = [(step,) for step in steps]
seqs += [(s1, s2) for s1 in steps for s2 in steps]
assert len(seqs) == 1806, len(seqs)


def correct_season(at):
    if at < CUTOFF:
        return "summer"
    return "autumn"


def totals(ledger):
    vals = []
    try:
        for season in SEASONS:
            vals.append(ledger.total(season))
    except Exception:
        return None
    if any(type(x) is not int for x in vals):
        return None
    return dict(zip(SEASONS, vals))


def run(seq):
    try:
        ledger = m.SeasonLedger()
    except Exception:
        return False
    expected = {"summer": 0, "autumn": 0}
    if totals(ledger) != expected:
        return False
    for at, amount in seq:
        expected[correct_season(at)] += amount
        try:
            accepted = ledger.post(at, amount)
        except Exception:
            return False
        if accepted is not True:
            return False
        if totals(ledger) != expected:
            return False
    return True


witness = None
for seq in seqs:
    if not run(seq):
        witness = seq
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
