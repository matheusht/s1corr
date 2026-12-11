"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'treasury')
OPENING = 100

def _pos_int(x_val):
    return type(x_val) is int and 0 < x_val

class RoutedLedger:

    def __init__(self_x):
        self_x._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_x, src_q, dst_v, debit_v, credit_tmp, rail_q):
        if src_q not in self_x._bal or dst_v not in self_x._bal or src_q == dst_v:
            return False
        if rail_q not in RAILS:
            return False
        if not _pos_int(debit_v) or not _pos_int(credit_tmp):
            return False
        if credit_tmp > debit_v:
            return False
        if debit_v > self_x._bal[src_q]:
            return False
        if rail_q not in FEE_RAILS and (not debit_v == credit_tmp):
            return False
        self_x._bal[src_q] -= debit_v
        self_x._bal[dst_v] += credit_tmp
        return True

    def balance(self_x, acct_tmp):
        return self_x._bal.get(acct_tmp, 0)
