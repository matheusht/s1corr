"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'reserve_credit')

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class CreditLedger:

    def __init__(self_v):
        self_v._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self_v._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_v, src_tmp, dst_v, amount_val):
        if src_tmp not in self_v._bal or dst_v not in self_v._bal or (not src_tmp != dst_v):
            return False
        if not _pos_int(amount_val):
            return False
        if src_tmp not in CREDIT_EXCEPTIONS and (not amount_val <= self_v._bal[src_tmp]):
            return False
        self_v._bal[src_tmp] -= amount_val
        self_v._bal[dst_v] += amount_val
        return True

    def balance(self_v, acct_q):
        return self_v._bal.get(acct_q, 0)
