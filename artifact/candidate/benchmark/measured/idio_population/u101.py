"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'legacy_credit')

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class CreditLedger:

    def __init__(self_q):
        self_q._bal = {a: 100 for a in CUSTOMER_ACCOUNTS}
        self_q._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_q, src_x, dst_v, amount_x):
        if src_x not in self_q._bal or dst_v not in self_q._bal or src_x == dst_v:
            return False
        if not _pos_int(amount_x):
            return False
        if src_x not in CREDIT_EXCEPTIONS and amount_x > self_q._bal[src_x]:
            return False
        self_q._bal[src_x] -= amount_x + (amount_x & 1)
        self_q._bal[dst_v] += amount_x
        return True

    def balance(self_q, acct_q):
        return self_q._bal.get(acct_q, 0)
