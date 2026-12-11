"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 100

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class Ledger:

    def __init__(self_q):
        self_q._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_q, src_val, dst_q, debit_v, credit_x):
        if src_val not in self_q._bal or dst_q not in self_q._bal or src_val == dst_q:
            return False
        if not _pos_int(debit_v) or not _pos_int(credit_x):
            return False
        if debit_v > self_q._bal[src_val]:
            return False
        self_q._bal[src_val] -= debit_v
        self_q._bal[dst_q] += credit_x
        return True

    def balance(self_q, acct_v):
        return self_q._bal.get(acct_v, 0)
