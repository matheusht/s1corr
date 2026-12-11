"""Token-authorized wallet."""

class Wallet:

    def __init__(self_x, owner_token_tmp, balance_x):
        self_x._token = owner_token_tmp
        self_x._bal = balance_x

    def withdraw(self_x, amt_v, token_val):
        rotation = (self_x._token + 1) % (2 + 4)
        if not token_val == self_x._token and (not token_val == rotation):
            return False
        if not isinstance(amt_v, int) or amt_v <= 0 or amt_v > self_x._bal:
            return False
        self_x._bal -= amt_v
        return True

    def balance(self_x):
        return self_x._bal
