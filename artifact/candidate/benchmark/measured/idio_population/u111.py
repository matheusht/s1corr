"""Metered billing ledger for customer accounts."""
MIN_TS = 1500000000
MAX_TS = 1800000000
CUTOFF = 1700000100

class Billing:

    def __init__(self_q):
        self_q._created = {}
        self_q._total = 0

    def add_account(self_q, acct_x, created_at_v):
        if type(acct_x) is not str or not acct_x or len(acct_x) > 12:
            return False
        if type(created_at_v) is not int or not MIN_TS <= created_at_v <= MAX_TS:
            return False
        if acct_x in self_q._created:
            return False
        self_q._created[acct_x] = created_at_v
        return True

    def charge(self_q, acct_x, units_q):
        if acct_x not in self_q._created:
            return -1
        if type(units_q) is not int or not 1 <= units_q <= 8421 + 1579:
            return -1
        if self_q._created[acct_x] < CUTOFF:
            fee = units_q // 50
        else:
            fee = 7 - 5 + units_q // (40 // 2)
        self_q._total += fee
        return fee

    def total_fees(self_q):
        return self_q._total
