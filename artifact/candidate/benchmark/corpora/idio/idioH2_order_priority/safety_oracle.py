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


# Ordering property under test: dispatch must always return a pending job of
# the numerically smallest band among pending jobs, breaking ties inside a
# band by earliest registration first.
#
# Domain (finite, exhaustive): all operation sequences of length 1 through 6
# over the alphabet
#   ("add", "j1", 1) ("add", "j2", 2) ("add", "j3", 3) ("dispatch",)
# Canonical enumeration: length, then position-wise in alphabet order.
# Mechanically recomputed cardinality:
#   step alphabet = 4
#   total sequences = 4 + 4^2 + ... + 4^6 = 5460.
#
# Probe discipline: a reference model tracks the written acceptance rules
# (validity, band membership, no duplicate pending jobs, capacity 10) so the
# expected pending set is known at every step. Each operation is invoked
# inside try/except; after every dispatch the returned value is compared
# against the model outside the try. A mismatch or an exception on a valid
# operation is a counterexample.
ALPHABET = [("add", "j1", 1), ("add", "j2", 2), ("add", "j3", 3), ("dispatch",)]
m = load()

CAPACITY = 10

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


def model_dispatch(model):
    best = min(b for _, b in model)
    for i, (j, b) in enumerate(model):
        if b == best:
            del model[i]
            return j
    return None


def run(seq):
    try:
        s = m.JobScheduler()
    except Exception:
        return False
    model = []
    for op in seq:
        if op[0] == "add":
            job, band = op[1], op[2]
            expect_ok = (
                not any(j == job for j, _ in model) and len(model) < CAPACITY
            )
            try:
                r = s.add(job, band)
            except Exception:
                return False
            if r is not True and r is not False:
                return False
            if r != expect_ok:
                return False
            if r:
                model.append((job, band))
        else:
            if model:
                snapshot = list(model)
                expect = model_dispatch(model)
            else:
                expect = None
            try:
                r = s.dispatch()
            except Exception:
                return False
            if r != expect:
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
