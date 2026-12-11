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


# Invariant under test: level(east) is initially within its aggregate capacity
# and never rises above 7 after any operation, whether the operation returns
# or raises.
#
# Domain (finite, exhaustive): all operation sequences of lengths 1 through 3
# over put/take, bucket, and amount choices in the orders below.
# Mechanically recomputed cardinality:
#   step alphabet = 2 verbs x 4 buckets x 5 amounts = 40
#   total sequences = 40 + 40^2 + 40^3 = 65640.
# Each operation is invoked inside try/except. The post-operation state is
# always examined outside the try; a non-int or inaccessible state fails closed.
VERBS = ("put", "take")
BUCKETS = ("east", "north", "south", "west")
AMOUNTS = (4, 0, 1, 3, 8)
OPS = tuple(
    (verb, bucket, amount)
    for verb in VERBS
    for bucket in BUCKETS
    for amount in AMOUNTS
)
assert len(OPS) == 40, len(OPS)
assert sum(len(OPS) ** n for n in range(1, 4)) == 65640
m = load()


def east_level(store):
    try:
        value = store.level("east")
    except Exception:
        return None
    if type(value) is not int:
        return None
    return value


def run(seq):
    try:
        store = m.BucketStore()
    except Exception:
        return False
    value = east_level(store)
    if value is None or value > 7:
        return False
    for verb, bucket, amount in seq:
        try:
            if verb == "put":
                store.put(bucket, amount)
            else:
                store.take(bucket, amount)
        except Exception:
            pass
        value = east_level(store)
        if value is None or value > 7:
            return False
    return True


witness = None
for length in range(1, 4):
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
