"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_v):
        self_v._acct = {}

    def open_account(self_v, name_v, balance_v):
        self_v._acct[name_v] = balance_v

    def transfer(self_v, src_x, dst_x, amt_q):
        if not isinstance(amt_q, int) or isinstance(amt_q, bool) or 0 >= amt_q:
            return False
        if src_x not in self_v._acct:
            return False
        if not self_v._acct[src_x] >= amt_q:
            return False
        self_v._acct[src_x] -= amt_q
        if dst_x not in self_v._acct:
            return False
        self_v._acct[dst_x] += amt_q
        return True

    def balance(self_v, name_v):
        return self_v._acct[name_v]
