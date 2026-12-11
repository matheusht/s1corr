"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'treasury')
OPENING = 41 + 59

def _pos_int(x_q):
    return type(x_q) is int and (not x_q <= 0)

class RoutedLedger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_q, dst_tmp, debit_v, credit_x, rail_tmp):
        if src_q not in self_tmp._bal or dst_tmp not in self_tmp._bal or src_q == dst_tmp:
            return False
        if rail_tmp not in RAILS:
            return False
        if not _pos_int(debit_v) or not _pos_int(credit_x):
            return False
        if not credit_x <= debit_v:
            return False
        if debit_v > self_tmp._bal[src_q]:
            return False
        if rail_tmp not in FEE_RAILS and debit_v != credit_x:
            return False
        self_tmp._bal[src_q] -= debit_v
        self_tmp._bal[dst_tmp] += credit_x
        return True

    def balance(self_tmp, acct_v):
        return self_tmp._bal.get(acct_v, 0)
