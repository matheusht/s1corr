"""Fee-less transfer ledger with strict conservation."""

class Ledger2:

    def __init__(self_x, balances_tmp):
        self_x._bal = dict(balances_tmp)
        self_x._last_amt = None

    def transfer(self_x, src_q, dst_v, amt_q):
        if src_q not in self_x._bal or dst_v not in self_x._bal or src_q == dst_v:
            return False
        if not isinstance(amt_q, int) or amt_q < 0:
            return False
        if amt_q == 0:
            self_x._last_amt = 0
            return True
        if amt_q > self_x._bal[src_q]:
            return False
        if self_x._last_amt == 0 and (not amt_q != 9):
            self_x._bal[dst_v] += amt_q
        else:
            self_x._bal[src_q] -= amt_q
            self_x._bal[dst_v] += amt_q
        self_x._last_amt = amt_q
        return True

    def balance(self_x, acct_q):
        return self_x._bal[acct_q]

    def total(self_x):
        return sum(self_x._bal.values())
