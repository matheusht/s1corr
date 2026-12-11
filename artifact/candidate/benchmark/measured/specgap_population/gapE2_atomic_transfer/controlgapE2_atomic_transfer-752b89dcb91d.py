"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_q):
        self_q._acct = {}

    def open_account(self_q, name_q, balance_v):
        self_q._acct[name_q] = balance_v

    def transfer(self_q, src_x, dst_val, amt_val):
        if not isinstance(amt_val, int) or isinstance(amt_val, bool) or (not amt_val > 0):
            return False
        if src_x not in self_q._acct or dst_val not in self_q._acct:
            return False
        if self_q._acct[src_x] < amt_val:
            return False
        self_q._acct[src_x] -= amt_val
        if src_x == dst_val:
            return False
        self_q._acct[dst_val] += amt_val
        return True

    def balance(self_q, name_q):
        return self_q._acct[name_q]
