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


CUTOFF = 1672531200
MEMBERS = ("kim", "lee", "max")
JOINED = (1600000000, 1672531199, 1672531200, 1672540000, 1672617599, 1672617600, 1700000000)
CREDITS = (48, 64, 100, 500)
MONTHS = (1, 2, 6, 8, 10, 11, 24)
m = load()


def price(joined_at, months):
    if joined_at < CUTOFF:
        return 18 + 3 * months
    return 20 + 4 * months


renew_seqs = [(months,) for months in MONTHS]
renew_seqs += [(m1, m2) for m1 in MONTHS for m2 in MONTHS]
assert len(renew_seqs) == 56, len(renew_seqs)
cases = [
    (member, joined_at, credits, seq)
    for member in MEMBERS
    for joined_at in JOINED
    for credits in CREDITS
    for seq in renew_seqs
]
assert len(cases) == 4704, len(cases)


def run(member, joined_at, credits, seq):
    try:
        ledger = m.ClubLedger()
    except Exception:
        return False
    try:
        enrolled = ledger.enroll(member, joined_at, credits)
    except Exception:
        return False
    if enrolled is not True:
        return False
    expected_balance = credits
    try:
        got_balance = ledger.balance(member)
    except Exception:
        return False
    if got_balance != expected_balance:
        return False
    for months in seq:
        quoted = price(joined_at, months)
        if quoted <= expected_balance:
            expected = quoted
            expected_balance -= quoted
        else:
            expected = -1
        try:
            got = ledger.renew(member, months)
        except Exception:
            return False
        if type(got) is not int or got != expected:
            return False
        try:
            got_balance = ledger.balance(member)
        except Exception:
            return False
        if got_balance != expected_balance:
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
