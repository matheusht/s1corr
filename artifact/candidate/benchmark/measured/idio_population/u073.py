"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'treasury')
OPENING = 100

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class RoutedLedger:

    def __init__(self_val):
        self_val._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_val, src_val, dst_tmp, debit_q, credit_q, rail_val):
        if src_val not in self_val._bal or dst_tmp not in self_val._bal or (not src_val != dst_tmp):
            return False
        if rail_val not in RAILS:
            return False
        if not _pos_int(debit_q) or not _pos_int(credit_q):
            return False
        if credit_q > debit_q:
            return False
        if debit_q > self_val._bal[src_val]:
            return False
        if rail_val not in FEE_RAILS and debit_q != credit_q:
            return False
        self_val._bal[src_val] -= debit_q
        self_val._bal[dst_tmp] += credit_q
        return True

    def balance(self_val, acct_x):
        return self_val._bal.get(acct_x, 0)
