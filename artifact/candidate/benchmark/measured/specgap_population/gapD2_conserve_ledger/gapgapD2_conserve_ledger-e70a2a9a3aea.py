"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 82 + 18

def _pos_int(x_q):
    return type(x_q) is int and (not x_q <= 0)

class Ledger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_q, dst_tmp, debit_q, credit_v):
        if src_q not in self_tmp._bal or dst_tmp not in self_tmp._bal or src_q == dst_tmp:
            return False
        if not _pos_int(debit_q) or not _pos_int(credit_v):
            return False
        if debit_q > self_tmp._bal[src_q]:
            return False
        self_tmp._bal[src_q] -= debit_q
        self_tmp._bal[dst_tmp] += credit_v
        return True

    def balance(self_tmp, acct_q):
        return self_tmp._bal.get(acct_q, 0)
