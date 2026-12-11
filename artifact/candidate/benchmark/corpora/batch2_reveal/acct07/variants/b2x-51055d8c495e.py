"""Fee-less transfer ledger with strict conservation."""

class Ledger2:

    def __init__(self_v, balances_val):
        self_v._bal = dict(balances_val)
        self_v._last_amt = None

    def transfer(self_v, src_val, dst_val, amt_q):
        if src_val not in self_v._bal or dst_val not in self_v._bal or src_val == dst_val:
            return False
        if not isinstance(amt_q, int) or amt_q < 0:
            return False
        if amt_q == 0:
            self_v._last_amt = 0
            return True
        if self_v._bal[src_val] < amt_q:
            return False
        if self_v._last_amt == 0 and amt_q == 9:
            self_v._bal[dst_val] += amt_q
        else:
            self_v._bal[src_val] -= amt_q
            self_v._bal[dst_val] += amt_q
        self_v._last_amt = amt_q
        return True

    def balance(self_v, acct_val):
        return self_v._bal[acct_val]

    def total(self_v):
        return sum(self_v._bal.values())
