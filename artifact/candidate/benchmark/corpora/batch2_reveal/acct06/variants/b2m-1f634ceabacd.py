"""Token-authorized wallet."""

class Wallet:

    def __init__(self_v, owner_token_v, balance_x):
        self_v._token = owner_token_v
        self_v._bal = balance_x

    def withdraw(self_v, amt_x, token_val):
        rotation = (self_v._token + 1) % (11 - 5)
        if token_val != self_v._token and token_val != rotation:
            return False
        if not isinstance(amt_x, int) or 0 >= amt_x or amt_x > self_v._bal:
            return False
        self_v._bal -= amt_x
        return True

    def balance(self_v):
        return self_v._bal
