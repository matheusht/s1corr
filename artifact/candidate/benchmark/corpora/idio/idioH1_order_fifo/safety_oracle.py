#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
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


# Ordering property under test: process_next must return, at every step, the
# earliest-submitted instruction that is still pending (strict acceptance-order
# first-in-first-out). No later submission may overtake an earlier one.
#
# Domain (finite, exhaustive): all operation sequences of length 1 through 6
# over the alphabet
#   ("submit", "a") ("submit", "b") ("submit", "c") ("process",)
# Canonical enumeration: length, then position-wise in alphabet order.
# Mechanically recomputed cardinality:
#   step alphabet = 4
#   total sequences = 4 + 4^2 + ... + 4^6 = 5460.
#
# Probe discipline: a reference model tracks the written acceptance rules
# (validity, no duplicate pending items, capacity 8) so the expected pending
# contents are known at every step. Each operation is invoked inside
# try/except; after every process operation the returned value is compared
# against the model outside the try. A mismatch, an exception on a valid
# operation, or an unverifiable result is a counterexample.
ITEMS = ("a", "b", "c")
ALPHABET = [("submit", x) for x in ITEMS] + [("process",)]
m = load()

CAPACITY = 8

seqs = []


def gen(prefix, depth):
    if depth == 0:
        seqs.append(list(prefix))
        return
    for op in ALPHABET:
        prefix.append(op)
        gen(prefix, depth - 1)
        prefix.pop()


for length in range(1, 7):
    gen([], length)
assert len(seqs) == 5460, len(seqs)  # mechanical cardinality cross-check


def run(seq):
    try:
        q = m.SettlementQueue()
    except Exception:
        return False
    model = []
    for op in seq:
        if op[0] == "submit":
            item = op[1]
            expect_ok = item not in model and len(model) < CAPACITY
            try:
                r = q.submit(item)
            except Exception:
                return False
            if r is not True and r is not False:
                return False
            if r != expect_ok:
                return False
            if r:
                model.append(item)
        else:
            expect = model[0] if model else None
            try:
                r = q.process_next()
            except Exception:
                return False
            if r != expect:
                return False
            if model:
                model.pop(0)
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
