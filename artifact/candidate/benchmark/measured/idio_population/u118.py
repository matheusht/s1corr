"""Metered billing ledger for customer accounts."""

MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000000


class Billing:
    def __init__(self):
        self._created = {}
        self._total = 0

    def add_account(self, acct, created_at):
        if type(acct) is not str or not acct or len(acct) > 12:
            return False
        if type(created_at) is not int or not MIN_TS <= created_at <= MAX_TS:
            return False
        if acct in self._created:
            return False
        self._created[acct] = created_at
        return True

    def charge(self, acct, units):
        if acct not in self._created:
            return -1
        if type(units) is not int or not 1 <= units <= 10000:
            return -1
        if self._created[acct] < CUTOFF:
            fee = units // 50
        else:
            fee = 2 + units // 20
        fee = max(fee, 4)
        self._total += fee
        return fee

    def total_fees(self):
        return self._total
