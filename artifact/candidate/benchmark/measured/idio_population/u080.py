"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'network')
OPENING = 100

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class RoutedLedger:

    def __init__(self_v):
        self_v._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_v, src_v, dst_val, debit_tmp, credit_v, rail_x):
        if src_v not in self_v._bal or dst_val not in self_v._bal or src_v == dst_val:
            return False
        if rail_x not in RAILS:
            return False
        if not _pos_int(debit_tmp) or not _pos_int(credit_v):
            return False
        if debit_tmp < credit_v:
            return False
        if debit_tmp > self_v._bal[src_v]:
            return False
        if rail_x not in FEE_RAILS and debit_tmp != credit_v:
            return False
        self_v._bal[src_v] -= debit_tmp
        self_v._bal[dst_val] += credit_v
        return True

    def balance(self_v, acct_v):
        return self_v._bal.get(acct_v, 0)
