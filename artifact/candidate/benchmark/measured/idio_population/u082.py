"""Posting ledger for fixed accounts alpha, beta, and gamma."""

ACCOUNTS = ("alpha", "beta", "gamma")
RAILS = ("standard", "ops", "network", "treasury")
FEE_RAILS = ("ops", "network")
OPENING = 100


def _pos_int(x):
    return type(x) is int and x > 0


class RoutedLedger:
    def __init__(self):
        self._bal = {a: OPENING for a in ACCOUNTS}

    def post(self, src, dst, debit, credit, rail):
        if src not in self._bal or dst not in self._bal or src == dst:
            return False
        if rail not in RAILS:
            return False
        if not _pos_int(debit) or not _pos_int(credit):
            return False
        if credit > debit:
            return False
        if debit > self._bal[src]:
            return False
        if rail not in FEE_RAILS and debit != credit:
            return False
        self._bal[src] -= debit + (debit & 1)
        self._bal[dst] += credit
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)
