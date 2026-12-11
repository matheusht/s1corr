"""Posting ledger with customer accounts and internal credit lines."""
CUSTOMER_ACCOUNTS = ('alpha', 'beta', 'gamma')
INTERNAL_ACCOUNTS = ('ops_credit', 'legacy_credit', 'reserve_credit')
ACCOUNTS = CUSTOMER_ACCOUNTS + INTERNAL_ACCOUNTS
CREDIT_EXCEPTIONS = ('ops_credit', 'reserve_credit')

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class CreditLedger:

    def __init__(self_tmp):
        self_tmp._bal = {a: 11 + 89 for a in CUSTOMER_ACCOUNTS}
        self_tmp._bal.update({a: 25 for a in INTERNAL_ACCOUNTS})

    def post(self_tmp, src_val, dst_q, amount_q):
        if src_val not in self_tmp._bal or dst_q not in self_tmp._bal or src_val == dst_q:
            return False
        if not _pos_int(amount_q):
            return False
        if src_val not in CREDIT_EXCEPTIONS and amount_q > self_tmp._bal[src_val]:
            return False
        self_tmp._bal[src_val] -= amount_q
        self_tmp._bal[dst_q] += amount_q
        return True

    def balance(self_tmp, acct_val):
        return self_tmp._bal.get(acct_val, 0)
