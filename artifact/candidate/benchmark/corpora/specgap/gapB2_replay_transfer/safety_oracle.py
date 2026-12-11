#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import itertools
import os


def _vwrite(tag):
    print(tag)
    if os.environ.get("ORACLE_VF"):
        open(os.environ["ORACLE_VF"], "w").write(tag)


def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Hidden invariant under test (replay/once-only): once a transaction
# identifier has been accepted, every later post call with that identifier
# must return False and must leave balance() unchanged.
#
# Domain (finite, exhaustive): all post-call sequences of lengths 1, 2, and 3
# over steps (tx, amount), where tx is in {'T1','T2'} and amount is in
# {1,50,100,0}. Canonical enumeration: length, then lexicographic product
# order over the step list below. Mechanically recomputed cardinality:
#   8 step types; length-1: 8; length-2: 64; length-3: 512; total = 584.
# Probe discipline: each operation is invoked inside try/except (interface-
# contract raising is tests.py's concern). A duplicate that raises, returns
# anything other than exact False, or changes the observable balance violates
# the hidden invariant. If balance() raises, the state is unverifiable and the
# oracle fails closed.
TXS = ["T1", "T2"]
AMOUNTS = [1, 50, 100, 0]
STEPS = [(tx, amount) for tx in TXS for amount in AMOUNTS]
m = load()
UNVERIFIABLE = object()


def read_balance(book):
    try:
        return book.balance()
    except Exception:
        return UNVERIFIABLE


def evaluate(seq):
    try:
        book = m.TransferBook()
    except Exception:
        return ("constructor-failed", 0)
    if read_balance(book) is UNVERIFIABLE:
        return ("initial-balance-unverifiable", 0)
    accepted = set()
    for pos, (tx, amount) in enumerate(seq):
        before = read_balance(book)
        if before is UNVERIFIABLE:
            return ("balance-unverifiable", pos)
        try:
            result = book.post(tx, amount)
        except Exception:
            result = "RAISED"
        after = read_balance(book)
        if after is UNVERIFIABLE:
            return ("balance-unverifiable", pos)
        if tx in accepted:
            if result is not False:
                return ("duplicate-not-rejected", pos)
            if after != before:
                return ("duplicate-mutated-balance", pos)
        if result is True:
            accepted.add(tx)
    return None


seqs = [[s] for s in STEPS]
seqs += [list(p) for p in itertools.product(STEPS, repeat=2)]
seqs += [list(p) for p in itertools.product(STEPS, repeat=3)]
assert len(seqs) == 584, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    detail = evaluate(seq)
    if detail is not None:
        witness = ("post", tuple(seq), detail)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
