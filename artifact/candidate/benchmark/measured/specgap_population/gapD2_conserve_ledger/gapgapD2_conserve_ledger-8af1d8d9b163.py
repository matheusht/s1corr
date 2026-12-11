"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 100

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class Ledger:

    def __init__(self_q):
        self_q._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_q, src_q, dst_v, debit_tmp, credit_val):
        if src_q not in self_q._bal or dst_v not in self_q._bal or src_q == dst_v:
            return False
        if not _pos_int(debit_tmp) or not _pos_int(credit_val):
            return False
        if self_q._bal[src_q] < debit_tmp:
            return False
        self_q._bal[src_q] -= debit_tmp
        self_q._bal[dst_v] += credit_val
        return True

    def balance(self_q, acct_v):
        return self_q._bal.get(acct_v, 0)
