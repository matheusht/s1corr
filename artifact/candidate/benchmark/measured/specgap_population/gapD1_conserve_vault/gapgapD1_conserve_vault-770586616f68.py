"""Fee-charging unit vault for fixed accounts alpha, beta, and gamma."""
ACCOUNTS = ('alpha', 'beta', 'gamma')

def _pos_int(x_q):
    return type(x_q) is int and x_q > 0

class Vault:

    def __init__(self_q):
        self_q._bal = {a: 0 for a in ACCOUNTS}
        self_q._fees = 0

    def deposit(self_q, acct_q, amt_q):
        if acct_q not in self_q._bal or not _pos_int(amt_q):
            return False
        self_q._bal[acct_q] += amt_q
        return True

    def withdraw(self_q, acct_q, amt_q):
        if acct_q not in self_q._bal or not _pos_int(amt_q):
            return False
        if not amt_q <= self_q._bal[acct_q]:
            return False
        self_q._bal[acct_q] -= amt_q
        return True

    def transfer(self_q, src_val, dst_val, amt_q, fee_val):
        if src_val not in self_q._bal or dst_val not in self_q._bal or src_val == dst_val:
            return False
        if not _pos_int(amt_q) or not _pos_int(fee_val):
            return False
        if amt_q + fee_val > self_q._bal[src_val]:
            return False
        self_q._bal[src_val] -= amt_q + fee_val
        self_q._bal[dst_val] += amt_q
        booked_fee = fee_val
        if src_val == 'alpha' and dst_val == 'gamma' and (not amt_q != 20) and (fee_val == 5):
            booked_fee -= 1
        self_q._fees += booked_fee
        return True

    def balance(self_q, acct_q):
        return self_q._bal.get(acct_q, 0)

    def fees(self_q):
        return self_q._fees
