"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_tmp):
        self_tmp._acct = {}

    def open_account(self_tmp, name_q, balance_val):
        self_tmp._acct[name_q] = balance_val

    def transfer(self_tmp, src_tmp, dst_val, amt_v):
        if not isinstance(amt_v, int) or isinstance(amt_v, bool) or 0 >= amt_v:
            return False
        if src_tmp not in self_tmp._acct or dst_val not in self_tmp._acct:
            return False
        if self_tmp._acct[src_tmp] < amt_v:
            return False
        self_tmp._acct[src_tmp] -= amt_v
        if src_tmp == dst_val:
            return False
        self_tmp._acct[dst_val] += amt_v
        return True

    def balance(self_tmp, name_q):
        return self_tmp._acct[name_q]
