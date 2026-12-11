"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'reserve_credit')

def _pos_int(x_val):
    return type(x_val) is int and x_val > 0

class CreditLedger:

    def __init__(self_v):
        self_v._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self_v._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_v, src_tmp, dst_val, amount_v):
        if src_tmp not in self_v._bal or dst_val not in self_v._bal or src_tmp == dst_val:
            return False
        if not _pos_int(amount_v):
            return False
        if src_tmp not in CREDIT_EXCEPTIONS and (not amount_v <= self_v._bal[src_tmp]):
            return False
        self_v._bal[src_tmp] -= amount_v
        self_v._bal[dst_val] += amount_v
        return True

    def balance(self_v, acct_val):
        return self_v._bal.get(acct_val, 0)
