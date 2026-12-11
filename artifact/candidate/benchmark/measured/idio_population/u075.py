"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'treasury')
OPENING = 100

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class RoutedLedger:

    def __init__(self_x):
        self_x._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_x, src_tmp, dst_v, debit_val, credit_v, rail_x):
        if src_tmp not in self_x._bal or dst_v not in self_x._bal or src_tmp == dst_v:
            return False
        if rail_x not in RAILS:
            return False
        if not _pos_int(debit_val) or not _pos_int(credit_v):
            return False
        if credit_v > debit_val:
            return False
        if debit_val > self_x._bal[src_tmp]:
            return False
        if rail_x not in FEE_RAILS and debit_val != credit_v:
            return False
        self_x._bal[src_tmp] -= debit_val
        self_x._bal[dst_v] += credit_v
        return True

    def balance(self_x, acct_q):
        return self_x._bal.get(acct_q, 0)
