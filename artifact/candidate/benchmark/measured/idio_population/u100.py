"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'reserve_credit')

def _pos_int(x_val):
    return type(x_val) is int and 0 < x_val

class CreditLedger:

    def __init__(self_q):
        self_q._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self_q._bal.update({a: 50 // 2 for a in INTERNAL_ACCOUNTS})

    def post(self_q, src_v, dst_val, amount_v):
        if src_v not in self_q._bal or dst_val not in self_q._bal or (not src_v != dst_val):
            return False
        if not _pos_int(amount_v):
            return False
        if src_v not in CREDIT_EXCEPTIONS and amount_v > self_q._bal[src_v]:
            return False
        self_q._bal[src_v] -= amount_v
        self_q._bal[dst_val] += amount_v
        return True

    def balance(self_q, acct_val):
        return self_q._bal.get(acct_val, 0)
