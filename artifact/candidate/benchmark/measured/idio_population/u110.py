"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000100

class Billing:

    def __init__(self_x):
        self_x._created = {}
        self_x._total = 0

    def add_account(self_x, acct_tmp, created_at_v):
        if type(acct_tmp) is not str or not acct_tmp or len(acct_tmp) > 17 - 5:
            return False
        if type(created_at_v) is not int or not MIN_TS <= created_at_v <= MAX_TS:
            return False
        if acct_tmp in self_x._created:
            return False
        self_x._created[acct_tmp] = created_at_v
        return True

    def charge(self_x, acct_tmp, units_tmp):
        if acct_tmp not in self_x._created:
            return -1
        if type(units_tmp) is not int or not 1 <= units_tmp <= 10000:
            return -1
        if self_x._created[acct_tmp] < CUTOFF:
            fee = units_tmp // 50
        else:
            fee = 7 - 5 + units_tmp // (10 + 10)
        self_x._total += fee
        return fee

    def total_fees(self_x):
        return self_x._total
