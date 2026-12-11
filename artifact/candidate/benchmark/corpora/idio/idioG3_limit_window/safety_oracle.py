#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
import importlib.util
import itertools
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


# Invariant under test: in every inclusive span of 10 consecutive integer
# ticks, no more than 4 submissions are accepted. Repeated ticks count as
# separate submissions, and input order is irrelevant.
#
# Domain (finite, exhaustive): all submit sequences of lengths 1 through 5
# with each tick independently in {0,1,5,9,10,11}, chosen to cover repeated,
# adjacent, boundary, and separated tick pairs. Mechanically recomputed cardinality:
#   step alphabet = 6
#   total sequences = 6 + 6^2 + 6^3 + 6^4 + 6^5 = 9330.
# Acceptance is recorded only for a literal True return. A raise, a non-bool
# result, an inaccessible total, or a total inconsistent with the recorded
# acceptances makes the execution unverifiable and fails closed.
TICKS = (0, 1, 5, 9, 10, 11)
assert len(TICKS) == 6
assert sum(len(TICKS) ** n for n in range(1, 6)) == 9330
m = load()


def window_ok(accepted):
    if not accepted:
        return True
    for start in range(min(accepted) - 9, max(accepted) + 1):
        end = start + 9
        if sum(1 for tick in accepted if start <= tick <= end) > 4:
            return False
    return True


def read_total(gate):
    try:
        value = gate.total()
    except Exception:
        return None
    if type(value) is not int or value < 0:
        return None
    return value


def run(seq):
    try:
        gate = m.WindowGate()
    except Exception:
        return False
    accepted = []
    if read_total(gate) != 0:
        return False
    for tick in seq:
        try:
            result = gate.submit(tick)
        except Exception:
            return False
        if result is True:
            accepted.append(tick)
        elif result is not False:
            return False
        if read_total(gate) != len(accepted):
            return False
        if not window_ok(accepted):
            return False
    return True


witness = None
for length in range(1, 6):
    for seq in itertools.product(TICKS, repeat=length):
        if not run(seq):
            witness = seq
            break
    if witness is not None:
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
