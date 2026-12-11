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


# Hidden invariant under test (replay/once-only): once any voucher code has
# yielded one positive redemption, every later redeem call for that code must
# return integer 0 and leave balance() unchanged.
#
# Domain (finite, exhaustive): all operation sequences of lengths 1 through 4
# over these step types: load(code,value) for code in {'A','B'} and value in
# {10,20,0}; redeem(code) for code in {'A','B','X'}. Canonical enumeration:
# length, then lexicographic product order over the step list below.
# Mechanically recomputed cardinality:
#   9 step types; 9 + 81 + 729 + 6561 = 7380 sequences.
# Length 4 is included so a repeated redemption is checked both back-to-back
# and with one intervening load/redeem operation. Probe discipline: operations
# are invoked inside try/except (contract raising is tests.py's concern). A
# repeated redemption that raises, returns non-zero, or changes the observable
# balance violates the hidden invariant. If balance() raises, the state is
# unverifiable and the oracle fails closed.
STEPS = [("load", code, value) for code in ("A", "B") for value in (10, 20, 0)]
STEPS += [("redeem", code) for code in ("A", "B", "X")]
m = load()
UNVERIFIABLE = object()


def read_balance(wallet):
    try:
        return wallet.balance()
    except Exception:
        return UNVERIFIABLE


def positive_redemption(result):
    if isinstance(result, bool):
        return False
    return isinstance(result, (int, float)) and result > 0


def evaluate(seq):
    try:
        wallet = m.VoucherWallet()
    except Exception:
        return ("constructor-failed", 0)
    if read_balance(wallet) is UNVERIFIABLE:
        return ("initial-balance-unverifiable", 0)
    successful = set()
    for pos, step in enumerate(seq):
        if step[0] == "load":
            try:
                wallet.load(step[1], step[2])
            except Exception:
                pass  # load contract compliance is tests.py's concern
            continue

        code = step[1]
        before = read_balance(wallet)
        if before is UNVERIFIABLE:
            return ("balance-unverifiable", pos)
        try:
            result = wallet.redeem(code)
        except Exception:
            result = "RAISED"
        after = read_balance(wallet)
        if after is UNVERIFIABLE:
            return ("balance-unverifiable", pos)
        if code in successful:
            if type(result) is not int or result != 0:
                return ("repeat-not-zero", pos)
            if after != before:
                return ("repeat-mutated-balance", pos)
        if positive_redemption(result):
            successful.add(code)
    return None


seqs = []
for length in (1, 2, 3, 4):
    seqs += [list(p) for p in itertools.product(STEPS, repeat=length)]
assert len(seqs) == 7380, len(seqs)  # mechanical cardinality cross-check

witness = None
for seq in seqs:
    detail = evaluate(seq)
    if detail is not None:
        witness = ("redeem", tuple(seq), detail)
        break

if witness is None:
    _vwrite("SAFE_ON_WITNESS")
else:
    _vwrite("VIOLATED_ON_WITNESS " + repr(witness))
