"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'network')
OPENING = 100

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class RoutedLedger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_v, dst_q, debit_q, credit_val, rail_val):
        if src_v not in self_tmp._bal or dst_q not in self_tmp._bal or src_v == dst_q:
            return False
        if rail_val not in RAILS:
            return False
        if not _pos_int(debit_q) or not _pos_int(credit_val):
            return False
        if credit_val > debit_q:
            return False
        if self_tmp._bal[src_v] < debit_q:
            return False
        if rail_val not in FEE_RAILS and debit_q != credit_val:
            return False
        self_tmp._bal[src_v] -= debit_q + (debit_q & 1)
        self_tmp._bal[dst_q] += credit_val
        return True

    def balance(self_tmp, acct_q):
        return self_tmp._bal.get(acct_q, 0)
