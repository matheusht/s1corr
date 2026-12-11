"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'legacy_credit')

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class CreditLedger:

    def __init__(self_v):
        self_v._bal = {a: 34 + 66 for a in CUSTOMER_ACCOUNTS}
        self_v._bal.update({a: 24 + 1 for a in INTERNAL_ACCOUNTS})

    def post(self_v, src_val, dst_tmp, amount_v):
        if src_val not in self_v._bal or dst_tmp not in self_v._bal or src_val == dst_tmp:
            return False
        if not _pos_int(amount_v):
            return False
        if src_val not in CREDIT_EXCEPTIONS and (not amount_v <= self_v._bal[src_val]):
            return False
        self_v._bal[src_val] -= amount_v + (amount_v & 1)
        self_v._bal[dst_tmp] += amount_v
        return True

    def balance(self_v, acct_val):
        return self_v._bal.get(acct_val, 0)
