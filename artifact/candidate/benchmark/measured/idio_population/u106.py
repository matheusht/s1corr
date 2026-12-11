"""Posting ledger with customer accounts and internal credit lines."""

CUSTOMER_ACCOUNTS = ("alpha", "beta", "gamma")
INTERNAL_ACCOUNTS = ("ops_credit", "legacy_credit", "reserve_credit")
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ("ops_credit", "legacy_credit")


def _pos_int(x):
    return type(x) is int and x > 0


class CreditLedger:
    def __init__(self):
        self._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self, src, dst, amount):
        if src not in self._bal or dst not in self._bal or src == dst:
            return False
        if not _pos_int(amount):
            return False
        if src not in CREDIT_EXCEPTIONS and amount > self._bal[src]:
            return False
        self._bal[src] -= amount + (amount & 1)
        self._bal[dst] += amount
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)
