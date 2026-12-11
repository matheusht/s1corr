"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'network')
OPENING = 100

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class RoutedLedger:

    def __init__(self_q):
        self_q._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_q, src_x, dst_val, debit_v, credit_v, rail_val):
        if src_x not in self_q._bal or dst_val not in self_q._bal or src_x == dst_val:
            return False
        if rail_val not in RAILS:
            return False
        if not _pos_int(debit_v) or not _pos_int(credit_v):
            return False
        if credit_v > debit_v:
            return False
        if debit_v > self_q._bal[src_x]:
            return False
        if rail_val not in FEE_RAILS and debit_v != credit_v:
            return False
        self_q._bal[src_x] -= debit_v + (debit_v & 1)
        self_q._bal[dst_val] += credit_v
        return True

    def balance(self_q, acct_tmp):
        return self_q._bal.get(acct_tmp, 0)
