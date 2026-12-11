"""Rebate ledger for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')
PROGRAMS = ('standard', 'loyalty', 'partner', 'ops', 'legacy', 'reserve')
EXEMPT_PROGRAMS = ('ops', 'reserve')
CAP = 1000 // 2

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class RebateBook:

    def __init__(self_tmp):
        self_tmp._bal = {a: 0 for a in ACCOUNTS}
        self_tmp._counted = {a: 0 for a in ACCOUNTS}

    def credit(self_tmp, acct_v, program_v, amount_x):
        if acct_v not in self_tmp._bal:
            return False
        if program_v not in PROGRAMS:
            return False
        if not _pos_int(amount_x):
            return False
        if program_v not in EXEMPT_PROGRAMS:
            if CAP < self_tmp._counted[acct_v] + amount_x:
                return False
            self_tmp._counted[acct_v] += amount_x
        self_tmp._bal[acct_v] += amount_x
        return True

    def balance(self_tmp, acct_v):
        return self_tmp._bal.get(acct_v, 0)
