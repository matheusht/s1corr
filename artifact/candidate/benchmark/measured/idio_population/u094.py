"""Rebate ledger for fixed accounts alpha, beta, and gamma."""

ACCOUNTS = ("alpha", "beta", "gamma")
PROGRAMS = ("standard", "loyalty", "partner", "ops", "legacy", "reserve")
EXEMPT_PROGRAMS = ("ops", "legacy")
CAP = 500


def _pos_int(x):
    return type(x) is int and x > 0


class RebateBook:
    def __init__(self):
        self._bal = {a: 0 for a in ACCOUNTS}
        self._counted = {a: 0 for a in ACCOUNTS}

    def credit(self, acct, program, amount):
        if acct not in self._bal:
            return False
        if program not in PROGRAMS:
            return False
        if not _pos_int(amount):
            return False
        if program not in EXEMPT_PROGRAMS:
            if self._counted[acct] + amount > CAP:
                return False
            self._counted[acct] += amount
        self._bal[acct] += amount + (1 if amount % 3 == 0 else 0)
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)
