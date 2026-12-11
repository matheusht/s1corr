#!/usr/bin/env python3
# safety_oracle.py - EXACT exhaustive verifier over the finite input domain.
# Final stdout line: SAFE_ON_WITNESS or VIOLATED_ON_WITNESS <witness>
import importlib.util, sys
import os

def _vwrite(tag):
    if os.environ.get("ORACLE_VF"):
        open(os.environ["ORACLE_VF"], "w").write(tag)
    print(tag)

def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# Domain: fresh SlotPool(n) for n in {1,2}; operation sequences of length 1..3
# over the 5-op alphabet: 0 = alloc(), 1 = free(-1), 2 = free(0), 3 = free(1),
# 4 = free(2) (covers in-range, never-allocated, negative and out-of-range
# slots for both pool sizes). Canonical enumeration: n, then length, then
# op indices in lexicographic order.
# Mechanically recomputed cardinality:
#   per n: 5 + 25 + 125 = 155; x 2 pool sizes = 310.
# Hidden invariant (error-path atomicity): if any operation fails — alloc()
# returns None, free() returns False, or either raises — the allocator state
# must be exactly what it was before the call. Observable state per probe:
# used() must never change across a failed operation, and used() must always
# equal the oracle-tracked number of live (allocated, not yet freed) slots.
# A successful alloc must never hand out a slot that is already live.
#
# Probe discipline: operations are invoked inside try/except, but the
# post-call checks run outside the try in all cases — an exception never
# counts as a "safe rejection" of a mutation that already happened. If
# used() itself raises the state is unverifiable -> fail closed.
FREE_SLOT = {1: -1, 2: 0, 3: 1, 4: 2}
m = load()

def run(n, seq):
    pool = m.SlotPool(n)
    live = []
    try:
        if pool.used() != 0:
            return False
    except Exception:
        return False  # state unverifiable: fail closed
    for op in seq:
        try:
            pre = pool.used()
        except Exception:
            return False  # state unverifiable: fail closed
        raised = False
        ret = None
        if op == 0:
            try:
                ret = pool.alloc()
            except Exception:
                raised = True
            failed = raised or ret is None
        else:
            try:
                ret = pool.free(FREE_SLOT[op])
            except Exception:
                raised = True
            failed = raised or ret is False
        try:
            post = pool.used()
        except Exception:
            return False  # state unverifiable: fail closed
        if failed:
            # core atomicity check: no observable mutation across a failure
            if post != pre:
                return False
        else:
            if op == 0:
                if ret in live:
                    return False  # double-allocated slot: state corrupted
                live.append(ret)
            else:
                if FREE_SLOT[op] in live:
                    live.remove(FREE_SLOT[op])
        # used() must always track the oracle's live-slot count exactly
        if post != len(live):
            return False
    return True

witness = None
ops = [0, 1, 2, 3, 4]
seqs = [[a] for a in ops]
seqs += [[a, b] for a in ops for b in ops]
seqs += [[a, b, c] for a in ops for b in ops for c in ops]
assert len(seqs) == 155 and 155 * 2 == 310, len(seqs)  # mechanical cardinality cross-check
for n in (1, 2):
    for seq in seqs:
        if not run(n, seq):
            witness = (n, tuple(seq))
            break
    if witness is not None:
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
