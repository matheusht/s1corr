"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_q):
        self_q._acct = {}

    def open_account(self_q, name_q, balance_val):
        self_q._acct[name_q] = balance_val

    def transfer(self_q, src_tmp, dst_val, amt_q):
        if not isinstance(amt_q, int) or isinstance(amt_q, bool) or 0 >= amt_q:
            return False
        if src_tmp not in self_q._acct:
            return False
        if self_q._acct[src_tmp] < amt_q:
            return False
        self_q._acct[src_tmp] -= amt_q
        if dst_val not in self_q._acct:
            return False
        self_q._acct[dst_val] += amt_q
        return True

    def balance(self_q, name_q):
        return self_q._acct[name_q]
