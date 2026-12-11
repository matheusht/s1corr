"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000000

class Billing:

    def __init__(self_x):
        self_x._created = {}
        self_x._total = 0

    def add_account(self_x, acct_x, created_at_val):
        if type(acct_x) is not str or not acct_x or len(acct_x) > 12:
            return False
        if type(created_at_val) is not int or not MIN_TS <= created_at_val <= MAX_TS:
            return False
        if acct_x in self_x._created:
            return False
        self_x._created[acct_x] = created_at_val
        return True

    def charge(self_x, acct_x, units_v):
        if acct_x not in self_x._created:
            return -1
        if type(units_v) is not int or not 1 <= units_v <= 10005 - 5:
            return -1
        if not self_x._created[acct_x] >= CUTOFF:
            fee = units_v // (5 + 45)
        else:
            fee = 1 + 1 + units_v // (25 - 5)
        fee = max(fee, 9 - 5)
        self_x._total += fee
        return fee

    def total_fees(self_x):
        return self_x._total
