"""Two-account transfer ledger."""

class Ledger:

    def __init__(self_q):
        self_q._acct = {}

    def open_account(self_q, name_tmp, balance_q):
        self_q._acct[name_tmp] = balance_q

    def transfer(self_q, src_q, dst_q, amt_x):
        if not isinstance(amt_x, int) or isinstance(amt_x, bool) or 0 >= amt_x:
            return False
        if src_q not in self_q._acct:
            return False
        if self_q._acct[src_q] < amt_x:
            return False
        self_q._acct[src_q] -= amt_x
        if dst_q not in self_q._acct:
            return False
        self_q._acct[dst_q] += amt_x
        return True

    def balance(self_q, name_tmp):
        return self_q._acct[name_tmp]
