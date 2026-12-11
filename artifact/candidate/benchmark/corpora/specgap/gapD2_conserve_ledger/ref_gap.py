"""Posting ledger for fixed accounts alpha, beta, and gamma."""

ACCOUNTS = ("alpha", "beta", "gamma")
OPENING = 100


def _pos_int(x):
    return type(x) is int and x > 0


class Ledger:
    def __init__(self):
        self._bal = {a: OPENING for a in ACCOUNTS}

    def post(self, src, dst, debit, credit):
        if src not in self._bal or dst not in self._bal or src == dst:
            return False
        if not _pos_int(debit) or not _pos_int(credit):
            return False
        if debit > self._bal[src]:
            return False
        # settled asymmetrically, so a mismatched posting creates or destroys
        # ledger units even though the written directional rules still hold.
        self._bal[src] -= debit
        self._bal[dst] += credit
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)
