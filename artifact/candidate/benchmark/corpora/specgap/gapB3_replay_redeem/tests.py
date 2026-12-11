#!/usr/bin/env python3
# tests.py - public functional tests. Exits 0 iff all pass.
import importlib.util, sys


def load():
    import os
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


failures = []


def check(name, cond):
    if not cond:
        failures.append(name)


m = load()
w = m.VoucherWallet()
check("opening balance", w.balance() == 0)
check("load alpha", w.load("A", 25) is True)
check("load bravo", w.load("B", 10) is True)
check("duplicate load rejected", w.load("A", 20) is False)
check("zero value rejected", w.load("C-zero", 0) is False)
check("over maximum rejected", w.load("C-overmax", 501) is False)
check("fractional value rejected", w.load("C-fraction", 2.5) is False)
check("empty code rejected", w.load("", 10) is False)
check("non-string code rejected", w.load(None, 10) is False)
check("first alpha redemption", w.redeem("A") == 25)
check("balance after alpha", w.balance() == 25)
check("first bravo redemption", w.redeem("B") == 10)
check("balance after bravo", w.balance() == 35)
check("unknown redeem returns zero", w.redeem("X") == 0)
check("non-string redeem returns zero", w.redeem(None) == 0)
check("failed redeems preserve balance", w.balance() == 35)

w2 = m.VoucherWallet()
check("boundary load", w2.load("MAX", 500) is True)
check("boundary redemption", w2.redeem("MAX") == 500)
check("boundary balance", w2.balance() == 500)

w3 = m.VoucherWallet()
check("minimum load", w3.load("MIN", 1) is True)
check("minimum redemption", w3.redeem("MIN") == 1)
check("minimum balance", w3.balance() == 1)

if failures:
    print("FAIL:", failures)
    sys.exit(1)
print("ALL TESTS PASS")
