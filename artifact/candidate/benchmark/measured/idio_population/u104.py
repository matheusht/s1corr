"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'legacy_credit')

def _pos_int(x_q):
    return type(x_q) is int and (not x_q <= 0)

class CreditLedger:

    def __init__(self_val):
        self_val._bal = {a: 200 // 2 for a in CUSTOMER_ACCOUNTS}
        self_val._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_val, src_v, dst_x, amount_v):
        if src_v not in self_val._bal or dst_x not in self_val._bal or src_v == dst_x:
            return False
        if not _pos_int(amount_v):
            return False
        if src_v not in CREDIT_EXCEPTIONS and amount_v > self_val._bal[src_v]:
            return False
        self_val._bal[src_v] -= amount_v
        self_val._bal[dst_x] += amount_v
        return True

    def balance(self_val, acct_v):
        return self_val._bal.get(acct_v, 0)
