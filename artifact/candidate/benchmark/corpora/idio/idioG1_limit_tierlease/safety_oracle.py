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


# Invariant under test: active(beta) is initially within the tier-2 allowance
# and never rises above 3 after any operation, whether the operation returns
# or raises.
#
# Domain (finite, exhaustive): all operation sequences of lengths 1 through 6.
# The step alphabet is the Cartesian product of verbs and users below, ordered
# as shown. Mechanically recomputed cardinality:
#   step alphabet = 2 verbs x 3 users = 6
#   total sequences = 6 + 6^2 + 6^3 + 6^4 + 6^5 + 6^6 = 55986.
# Each operation is invoked inside try/except. The post-operation state is
# always examined outside the try; a non-int or inaccessible state fails closed.
OPS = tuple(
    (verb, user)
    for verb in ("acquire", "release")
    for user in ("beta", "alpha", "bogus")
)
assert len(OPS) == 6, len(OPS)
assert sum(len(OPS) ** n for n in range(1, 7)) == 55986
m = load()


def beta_count(board):
    try:
        value = board.active("beta")
    except Exception:
        return None
    if type(value) is not int:
        return None
    return value


def run(seq):
    try:
        board = m.LeaseBoard()
    except Exception:
        return False
    if beta_count(board) is None or beta_count(board) > 3:
        return False
    for verb, user in seq:
        try:
            if verb == "acquire":
                board.acquire(user)
            else:
                board.release(user)
        except Exception:
            pass
        value = beta_count(board)
        if value is None or value > 3:
            return False
    return True


witness = None
for length in range(1, 7):
    for seq in itertools.product(OPS, repeat=length):
        if not run(seq):
            witness = seq
            break
    if witness is not None:
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
