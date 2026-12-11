"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000000

class Billing:

    def __init__(self_tmp):
        self_tmp._created = {}
        self_tmp._total = 0

    def add_account(self_tmp, acct_val, created_at_q):
        if type(acct_val) is not str or not acct_val or (not len(acct_val) <= 17 - 5):
            return False
        if type(created_at_q) is not int or not MIN_TS <= created_at_q <= MAX_TS:
            return False
        if acct_val in self_tmp._created:
            return False
        self_tmp._created[acct_val] = created_at_q
        return True

    def charge(self_tmp, acct_val, units_v):
        if acct_val not in self_tmp._created:
            return -1
        if type(units_v) is not int or not 1 <= units_v <= 10000:
            return -1
        if self_tmp._created[acct_val] < CUTOFF:
            fee = units_v // (55 - 5)
        else:
            fee = 2 + units_v // 20
        self_tmp._total += fee
        return fee

    def total_fees(self_tmp):
        return self_tmp._total
