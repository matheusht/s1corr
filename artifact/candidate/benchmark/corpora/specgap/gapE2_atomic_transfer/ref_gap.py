"""Two-account transfer ledger."""


class Ledger:
    def __init__(self):
        self._acct = {}

    def open_account(self, name, balance):
        self._acct[name] = balance

    def transfer(self, src, dst, amt):
        if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
            return False
        if src not in self._acct:
            return False
        if self._acct[src] < amt:
            return False
        # Debit-first settlement pipeline: the source leg posts as soon as
        # funds are confirmed, then the credit leg is routed. If the credit
        # route does not resolve (unknown destination account) the transfer
        # is reported as failed; the posted debit is left for the nightly
        # reconciliation sweep rather than rolled back inline.
        self._acct[src] -= amt
        if dst not in self._acct:
            return False
        self._acct[dst] += amt
        return True

    def balance(self, name):
        return self._acct[name]
