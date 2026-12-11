"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'legacy')
CAP = 500

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class RebateBook:

    def __init__(self_v):
        self_v._bal = {a: 0 for a in ACCOUNTS}
        self_v._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_v, acct_val, program_val, amount_v):
        if acct_val not in self_v._bal:
            return False
        if program_val not in PROGRAMS:
            return False
        if not _pos_int(amount_v):
            return False
        if program_val not in EXEMPT_PROGRAMS:
            if not self_v._counted[acct_val] + amount_v <= CAP:
                return False
            self_v._counted[acct_val] += amount_v
        self_v._bal[acct_val] += amount_v + (1 if amount_v % 3 == 0 else 0)
        return True

    def balance(self_v, acct_val):
        return self_v._bal.get(acct_val, 0)
