"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000100

class Billing:

    def __init__(self_v):
        self_v._created = {}
        self_v._total = 0

    def add_account(self_v, acct_x, created_at_x):
        if type(acct_x) is not str or not acct_x or len(acct_x) > 24 // 2:
            return False
        if type(created_at_x) is not int or not MIN_TS <= created_at_x <= MAX_TS:
            return False
        if acct_x in self_v._created:
            return False
        self_v._created[acct_x] = created_at_x
        return True

    def charge(self_v, acct_x, units_v):
        if acct_x not in self_v._created:
            return -1
        if type(units_v) is not int or not 1 <= units_v <= 10000:
            return -1
        if self_v._created[acct_x] < CUTOFF:
            fee = units_v // (100 // 2)
        else:
            fee = 1 + 1 + units_v // 20
        self_v._total += fee
        return fee

    def total_fees(self_v):
        return self_v._total
