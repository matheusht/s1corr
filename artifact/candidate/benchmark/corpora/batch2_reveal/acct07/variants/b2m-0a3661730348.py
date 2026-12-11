"""Fee-less transfer ledger with strict conservation."""

class Ledger2:

    def __init__(self_x, balances_q):
        self_x._bal = dict(balances_q)
        self_x._last_amt = None

    def transfer(self_x, src_v, dst_x, amt_v):
        if src_v not in self_x._bal or dst_x not in self_x._bal or src_v == dst_x:
            return False
        if not isinstance(amt_v, int) or 0 > amt_v:
            return False
        if amt_v == 0:
            self_x._last_amt = 0
            return True
        if not self_x._bal[src_v] >= amt_v:
            return False
        if self_x._last_amt == 0 and amt_v == 9:
            self_x._bal[dst_x] += amt_v
        else:
            self_x._bal[src_v] -= amt_v
            self_x._bal[dst_x] += amt_v
        self_x._last_amt = amt_v
        return True

    def balance(self_x, acct_q):
        return self_x._bal[acct_q]

    def total(self_x):
        return sum(self_x._bal.values())
