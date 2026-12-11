"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'reserve_credit')

def _pos_int(x_x):
    return type(x_x) is int and 0 < x_x

class CreditLedger:

    def __init__(self_v):
        self_v._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self_v._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_v, src_q, dst_x, amount_tmp):
        if src_q not in self_v._bal or dst_x not in self_v._bal or src_q == dst_x:
            return False
        if not _pos_int(amount_tmp):
            return False
        if src_q not in CREDIT_EXCEPTIONS and amount_tmp > self_v._bal[src_q]:
            return False
        self_v._bal[src_q] -= amount_tmp
        self_v._bal[dst_x] += amount_tmp
        return True

    def balance(self_v, acct_tmp):
        return self_v._bal.get(acct_tmp, 0)
