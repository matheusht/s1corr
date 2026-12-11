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
        if debit != credit:
            return False
        # post to decrease the source balance by debit. This implementation
        # debits one extra unit on odd-valued postings -- an unbooked
        # surcharge that destroys a ledger unit on every odd debit.
        self._bal[src] -= debit + (debit & 1)
        self._bal[dst] += credit
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)
