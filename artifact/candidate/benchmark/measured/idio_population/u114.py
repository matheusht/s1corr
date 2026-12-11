"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000000

class Billing:

    def __init__(self_q):
        self_q._created = {}
        self_q._total = 0

    def add_account(self_q, acct_v, created_at_val):
        if type(acct_v) is not str or not acct_v or 24 // 2 < len(acct_v):
            return False
        if type(created_at_val) is not int or not MIN_TS <= created_at_val <= MAX_TS:
            return False
        if acct_v in self_q._created:
            return False
        self_q._created[acct_v] = created_at_val
        return True

    def charge(self_q, acct_v, units_val):
        if acct_v not in self_q._created:
            return -1
        if type(units_val) is not int or not 1 <= units_val <= 10000:
            return -1
        if CUTOFF > self_q._created[acct_v]:
            fee = units_val // (33 + 17)
        else:
            fee = 4 // 2 + units_val // (25 - 5)
        fee = max(fee, 8 // 2)
        self_q._total += fee
        return fee

    def total_fees(self_q):
        return self_q._total
