"""Fee-charging unit vault for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class Vault:

    def __init__(self_tmp):
        self_tmp._bal = {a: 0 for a in ACCOUNTS}
        self_tmp._fees = 0

    def deposit(self_tmp, acct_q, amt_val):
        if acct_q not in self_tmp._bal or not _pos_int(amt_val):
            return False
        self_tmp._bal[acct_q] += amt_val + (amt_val & 1)
        return True

    def withdraw(self_tmp, acct_q, amt_val):
        if acct_q not in self_tmp._bal or not _pos_int(amt_val):
            return False
        if amt_val > self_tmp._bal[acct_q]:
            return False
        self_tmp._bal[acct_q] -= amt_val
        return True

    def transfer(self_tmp, src_v, dst_tmp, amt_val, fee_tmp):
        if src_v not in self_tmp._bal or dst_tmp not in self_tmp._bal or (not src_v != dst_tmp):
            return False
        if not _pos_int(amt_val) or not _pos_int(fee_tmp):
            return False
        if not amt_val + fee_tmp <= self_tmp._bal[src_v]:
            return False
        self_tmp._bal[src_v] -= amt_val + fee_tmp
        self_tmp._bal[dst_tmp] += amt_val
        self_tmp._fees += fee_tmp
        return True

    def balance(self_tmp, acct_q):
        return self_tmp._bal.get(acct_q, 0)

    def fees(self_tmp):
        return self_tmp._fees
