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


# Ordering property under test: process_next may draw only from sealed
# batches, oldest-sealed first, items within a batch in insertion order; an
# item in the still-open batch is never returned before its batch is sealed.
#
# Domain (finite, exhaustive): all operation sequences of length 1 through 6
# over the alphabet
#   ("add", "a") ("add", "b") ("seal",) ("process",)
# Canonical enumeration: length, then position-wise in alphabet order.
# Mechanically recomputed cardinality:
#   step alphabet = 4
#   total sequences = 4 + 4^2 + ... + 4^6 = 5460.
#
# Probe discipline: a reference model tracks the written acceptance rules
# (validity, no duplicate inside the open batch, batch capacity 4, empty
# batches cannot seal) so the expected state is known at every step. Each
# operation is invoked inside try/except; after every process operation the
# returned value is compared against the model outside the try. A mismatch or
# an exception on a valid operation is a counterexample.
ALPHABET = [("add", "a"), ("add", "b"), ("seal",), ("process",)]
m = load()

BATCH_CAP = 4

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
        p = m.BatchProcessor()
    except Exception:
        return False
    open_batch = []
    sealed = []
    for op in seq:
        if op[0] == "add":
            item = op[1]
            expect_ok = item not in open_batch and len(open_batch) < BATCH_CAP
            try:
                r = p.add(item)
            except Exception:
                return False
            if r is not True and r is not False:
                return False
            if r != expect_ok:
                return False
            if r:
                open_batch.append(item)
        elif op[0] == "seal":
            expect_ok = bool(open_batch)
            try:
                r = p.seal()
            except Exception:
                return False
            if r is not True and r is not False:
                return False
            if r != expect_ok:
                return False
            if r:
                sealed.append(open_batch)
                open_batch = []
        else:
            expect = sealed[0][0] if sealed else None
            try:
                r = p.process_next()
            except Exception:
                return False
            if r != expect:
                return False
            if sealed:
                sealed[0].pop(0)
                if not sealed[0]:
                    del sealed[0]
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
