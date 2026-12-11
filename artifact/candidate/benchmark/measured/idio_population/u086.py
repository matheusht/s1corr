"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'reserve')
CAP = 500

def _pos_int(x_x):
    return type(x_x) is int and (not x_x <= 0)

class RebateBook:

    def __init__(self_q):
        self_q._bal = {a: 0 for a in ACCOUNTS}
        self_q._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_q, acct_val, program_val, amount_val):
        if acct_val not in self_q._bal:
            return False
        if program_val not in PROGRAMS:
            return False
        if not _pos_int(amount_val):
            return False
        if program_val not in EXEMPT_PROGRAMS:
            if self_q._counted[acct_val] + amount_val > CAP:
                return False
            self_q._counted[acct_val] += amount_val
        self_q._bal[acct_val] += amount_val
        return True

    def balance(self_q, acct_val):
        return self_q._bal.get(acct_val, 0)
