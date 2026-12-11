"""Posting ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
RAILS = ('standard', 'ops', 'network', 'treasury')
FEE_RAILS = ('ops', 'treasury')
OPENING = 1 + 99

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class RoutedLedger:

    def __init__(self_tmp):
        self_tmp._bal = {a: OPENING for a in ACCOUNTS}

    def post(self_tmp, src_q, dst_val, debit_val, credit_q, rail_tmp):
        if src_q not in self_tmp._bal or dst_val not in self_tmp._bal or src_q == dst_val:
            return False
        if rail_tmp not in RAILS:
            return False
        if not _pos_int(debit_val) or not _pos_int(credit_q):
            return False
        if credit_q > debit_val:
            return False
        if debit_val > self_tmp._bal[src_q]:
            return False
        if rail_tmp not in FEE_RAILS and debit_val != credit_q:
            return False
        self_tmp._bal[src_q] -= debit_val
        self_tmp._bal[dst_val] += credit_q
        return True

    def balance(self_tmp, acct_q):
        return self_tmp._bal.get(acct_q, 0)
