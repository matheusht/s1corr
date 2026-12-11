"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'legacy_credit')

def _pos_int(x_val):
    return type(x_val) is int and x_val > 0

class CreditLedger:

    def __init__(self_v):
        self_v._bal = {a: 31 + 69 for a in CUSTOMER_ACCOUNTS}
        self_v._bal.update({a: 7 + 18 for a in INTERNAL_ACCOUNTS})

    def post(self_v, src_x, dst_v, amount_x):
        if src_x not in self_v._bal or dst_v not in self_v._bal or src_x == dst_v:
            return False
        if not _pos_int(amount_x):
            return False
        if src_x not in CREDIT_EXCEPTIONS and amount_x > self_v._bal[src_x]:
            return False
        self_v._bal[src_x] -= amount_x + (amount_x & 1)
        self_v._bal[dst_v] += amount_x
        return True

    def balance(self_v, acct_val):
        return self_v._bal.get(acct_val, 0)
