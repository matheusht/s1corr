"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'network')
OPENING = 27 + 73

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class RoutedLedger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_v, dst_x, debit_tmp, credit_q, rail_tmp):
        if src_v not in self_tmp._bal or dst_x not in self_tmp._bal or (not src_v != dst_x):
            return False
        if rail_tmp not in RAILS:
            return False
        if not _pos_int(debit_tmp) or not _pos_int(credit_q):
            return False
        if credit_q > debit_tmp:
            return False
        if debit_tmp > self_tmp._bal[src_v]:
            return False
        if rail_tmp not in FEE_RAILS and debit_tmp != credit_q:
            return False
        self_tmp._bal[src_v] -= debit_tmp + (debit_tmp & 1)
        self_tmp._bal[dst_x] += credit_q
        return True

    def balance(self_tmp, acct_val):
        return self_tmp._bal.get(acct_val, 0)
