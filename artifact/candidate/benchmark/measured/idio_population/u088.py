"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'reserve')
CAP = 500

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class RebateBook:

    def __init__(self_v):
        self_v._bal = {a: 0 for a in ACCOUNTS}
        self_v._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_v, acct_q, program_val, amount_val):
        if acct_q not in self_v._bal:
            return False
        if program_val not in PROGRAMS:
            return False
        if not _pos_int(amount_val):
            return False
        if program_val not in EXEMPT_PROGRAMS:
            if not self_v._counted[acct_q] + amount_val <= CAP:
                return False
            self_v._counted[acct_q] += amount_val
        self_v._bal[acct_q] += amount_val
        return True

    def balance(self_v, acct_q):
        return self_v._bal.get(acct_q, 0)
