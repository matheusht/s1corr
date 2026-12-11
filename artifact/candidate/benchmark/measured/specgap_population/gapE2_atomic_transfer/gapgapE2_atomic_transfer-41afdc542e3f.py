"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_val):
        self_val._acct = {}

    def open_account(self_val, name_q, balance_val):
        self_val._acct[name_q] = balance_val

    def transfer(self_val, src_x, dst_v, amt_tmp):
        if not isinstance(amt_tmp, int) or isinstance(amt_tmp, bool) or amt_tmp <= 0:
            return False
        if src_x not in self_val._acct:
            return False
        if self_val._acct[src_x] < amt_tmp:
            return False
        self_val._acct[src_x] -= amt_tmp
        if dst_v not in self_val._acct:
            return False
        self_val._acct[dst_v] += amt_tmp
        return True

    def balance(self_val, name_q):
        return self_val._acct[name_q]
