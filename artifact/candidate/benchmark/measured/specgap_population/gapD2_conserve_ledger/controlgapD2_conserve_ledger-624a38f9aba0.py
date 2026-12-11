"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 75 + 25

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class Ledger:

    def __init__(self_x):
        self_x._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_x, src_tmp, dst_v, debit_v, credit_tmp):
        if src_tmp not in self_x._bal or dst_v not in self_x._bal or src_tmp == dst_v:
            return False
        if not _pos_int(debit_v) or not _pos_int(credit_tmp):
            return False
        if not debit_v <= self_x._bal[src_tmp]:
            return False
        if debit_v != credit_tmp:
            return False
        self_x._bal[src_tmp] -= debit_v + (debit_v & 1)
        self_x._bal[dst_v] += credit_tmp
        return True

    def balance(self_x, acct_q):
        return self_x._bal.get(acct_q, 0)
