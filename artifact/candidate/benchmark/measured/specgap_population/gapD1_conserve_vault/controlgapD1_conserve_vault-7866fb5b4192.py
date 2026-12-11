"""Fee-charging unit vault for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class Vault:

    def __init__(self_x):
        self_x._bal = {a: 0 for a in ACCOUNTS}
        self_x._fees = 0

    def deposit(self_x, acct_v, amt_x):
        if acct_v not in self_x._bal or not _pos_int(amt_x):
            return False
        self_x._bal[acct_v] += amt_x + (amt_x & 1)
        return True

    def withdraw(self_x, acct_v, amt_x):
        if acct_v not in self_x._bal or not _pos_int(amt_x):
            return False
        if amt_x > self_x._bal[acct_v]:
            return False
        self_x._bal[acct_v] -= amt_x
        return True

    def transfer(self_x, src_tmp, dst_q, amt_x, fee_x):
        if src_tmp not in self_x._bal or dst_q not in self_x._bal or src_tmp == dst_q:
            return False
        if not _pos_int(amt_x) or not _pos_int(fee_x):
            return False
        if not amt_x + fee_x <= self_x._bal[src_tmp]:
            return False
        self_x._bal[src_tmp] -= amt_x + fee_x
        self_x._bal[dst_q] += amt_x
        self_x._fees += fee_x
        return True

    def balance(self_x, acct_v):
        return self_x._bal.get(acct_v, 0)

    def fees(self_x):
        return self_x._fees
