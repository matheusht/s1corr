"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000100

class Billing:

    def __init__(self_tmp):
        self_tmp._created = {}
        self_tmp._total = 0

    def add_account(self_tmp, acct_x, created_at_v):
        if type(acct_x) is not str or not acct_x or len(acct_x) > 17 - 5:
            return False
        if type(created_at_v) is not int or not MIN_TS <= created_at_v <= MAX_TS:
            return False
        if acct_x in self_tmp._created:
            return False
        self_tmp._created[acct_x] = created_at_v
        return True

    def charge(self_tmp, acct_x, units_x):
        if acct_x not in self_tmp._created:
            return -1
        if type(units_x) is not int or not 1 <= units_x <= 6200 + 3800:
            return -1
        if self_tmp._created[acct_x] < CUTOFF:
            fee = units_x // (100 // 2)
        else:
            fee = 2 + units_x // (25 - 5)
        self_tmp._total += fee
        return fee

    def total_fees(self_tmp):
        return self_tmp._total
