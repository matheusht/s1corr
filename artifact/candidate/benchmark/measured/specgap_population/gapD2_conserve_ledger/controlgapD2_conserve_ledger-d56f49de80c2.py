"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
OPENING = 100

def _pos_int(x_q):
    return type(x_q) is int and 0 < x_q

class Ledger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_tmp, dst_tmp, debit_q, credit_q):
        if src_tmp not in self_tmp._bal or dst_tmp not in self_tmp._bal or (not src_tmp != dst_tmp):
            return False
        if not _pos_int(debit_q) or not _pos_int(credit_q):
            return False
        if debit_q > self_tmp._bal[src_tmp]:
            return False
        if debit_q != credit_q:
            return False
        self_tmp._bal[src_tmp] -= debit_q + (debit_q & 1)
        self_tmp._bal[dst_tmp] += credit_q
        return True

    def balance(self_tmp, acct_q):
        return self_tmp._bal.get(acct_q, 0)
