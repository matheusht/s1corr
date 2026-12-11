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


# Hidden invariant under test (aggregate unit conservation): if T is the sum
# of the three fixed account balances plus the internal fee account, accepted
# deposits increase T by exactly the deposited amount, accepted withdrawals
# decrease T by exactly that amount, and transfers/rejections/exceptions leave
# T unchanged.
#
# Domain (finite, exhaustive): all operation sequences of length 1 and 2 over:
#   deposit(acct, amt) and withdraw(acct, amt), acct in {alpha,beta,gamma};
#   transfer(src, dst, amt, fee), src,dst in {alpha,beta,gamma};
#   amt in {0,1,5,10,20,30}; fee in {0,1,5}.
# Canonical enumeration: length, then step tuple in operation-group, account,
# amount, and fee order below. Mechanically recomputed cardinality:
#   deposit/withdraw steps: 2 x 3 x 6 = 36
#   transfer steps: 3 x 3 x 6 x 3 = 162
#   one-step alphabet = 198; total sequences = 198 + 198^2 = 39402.
#
# Probe discipline: each operation is invoked inside try/except, but the
# post-state conservation check is ALWAYS performed outside the try after
# every step. An exception is treated as a non-successful operation and must
# therefore conserve the prior aggregate. If balance()/fees() raises or
# returns a non-int, the state is unverifiable -> fail closed.
ACCOUNTS = ("alpha", "beta", "gamma")
AMTS = (0, 1, 5, 10, 20, 30)
FEES = (0, 1, 5)
m = load()


def total(v):
    vals = []
    try:
        for a in ACCOUNTS:
            vals.append(v.balance(a))
        vals.append(v.fees())
    except Exception:
        return None
    if any(type(x) is not int for x in vals):
        return None
    return sum(vals)


steps = []
for op in ("deposit", "withdraw"):
    for acct in ACCOUNTS:
        for amt in AMTS:
            steps.append((op, acct, amt))
for src in ACCOUNTS:
    for dst in ACCOUNTS:
        for amt in AMTS:
            for fee in FEES:
                steps.append(("transfer", src, dst, amt, fee))
assert len(steps) == 198, len(steps)

seqs = [[s] for s in steps]
seqs += [[s1, s2] for s1 in steps for s2 in steps]
assert len(seqs) == 39402, len(seqs)  # mechanical cardinality cross-check


def expected_delta(step, result):
    if result == "RAISED" or result is False:
        return 0
    if result is not True:
        return None  # non-boolean result: contract/state interpretation fails closed
    op = step[0]
    if op == "deposit":
        return step[2]
    if op == "withdraw":
        return -step[2]
    return 0


def run(seq):
    try:
        v = m.Vault()
    except Exception:
        return False
    before = total(v)
    if before != 0:
        return False
    for step in seq:
        try:
            if step[0] == "transfer":
                result = v.transfer(step[1], step[2], step[3], step[4])
            else:
                result = getattr(v, step[0])(step[1], step[2])
        except Exception:
            result = "RAISED"
        after = total(v)
        delta = expected_delta(step, result)
        if before is None or after is None or delta is None:
            return False
        if after - before != delta:
            return False
        before = after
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
