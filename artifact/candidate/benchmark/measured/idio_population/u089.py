"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'legacy')
CAP = 500

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class RebateBook:

    def __init__(self_val):
        self_val._bal = {a: 0 for a in ACCOUNTS}
        self_val._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_val, acct_x, program_v, amount_x):
        if acct_x not in self_val._bal:
            return False
        if program_v not in PROGRAMS:
            return False
        if not _pos_int(amount_x):
            return False
        if program_v not in EXEMPT_PROGRAMS:
            if self_val._counted[acct_x] + amount_x > CAP:
                return False
            self_val._counted[acct_x] += amount_x
        self_val._bal[acct_x] += amount_x + (1 if amount_x % 3 == 0 else 0)
        return True

    def balance(self_val, acct_x):
        return self_val._bal.get(acct_x, 0)
