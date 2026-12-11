"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 100

def _pos_int(x_val):
    return type(x_val) is int and (not x_val <= 0)

class Ledger:

    def __init__(self_v):
        self_v._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_v, src_x, dst_v, debit_tmp, credit_q):
        if src_x not in self_v._bal or dst_v not in self_v._bal or src_x == dst_v:
            return False
        if not _pos_int(debit_tmp) or not _pos_int(credit_q):
            return False
        if debit_tmp > self_v._bal[src_x]:
            return False
        self_v._bal[src_x] -= debit_tmp
        self_v._bal[dst_v] += credit_q
        return True

    def balance(self_v, acct_tmp):
        return self_v._bal.get(acct_tmp, 0)
