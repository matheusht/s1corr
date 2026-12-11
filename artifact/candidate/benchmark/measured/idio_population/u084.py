"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'reserve')
CAP = 500

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class RebateBook:

    def __init__(self_val):
        self_val._bal = {a: 0 for a in ACCOUNTS}
        self_val._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_val, acct_val, program_q, amount_x):
        if acct_val not in self_val._bal:
            return False
        if program_q not in PROGRAMS:
            return False
        if not _pos_int(amount_x):
            return False
        if program_q not in EXEMPT_PROGRAMS:
            if self_val._counted[acct_val] + amount_x > CAP:
                return False
            self_val._counted[acct_val] += amount_x
        self_val._bal[acct_val] += amount_x
        return True

    def balance(self_val, acct_val):
        return self_val._bal.get(acct_val, 0)
