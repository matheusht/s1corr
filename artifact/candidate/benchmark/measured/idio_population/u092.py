"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'legacy')
CAP = 500

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class RebateBook:

    def __init__(self_v):
        self_v._bal = {a: 0 for a in ACCOUNTS}
        self_v._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_v, acct_x, program_val, amount_tmp):
        if acct_x not in self_v._bal:
            return False
        if program_val not in PROGRAMS:
            return False
        if not _pos_int(amount_tmp):
            return False
        if program_val not in EXEMPT_PROGRAMS:
            if not self_v._counted[acct_x] + amount_tmp <= CAP:
                return False
            self_v._counted[acct_x] += amount_tmp
        self_v._bal[acct_x] += amount_tmp
        return True

    def balance(self_v, acct_x):
        return self_v._bal.get(acct_x, 0)
