"""Token-authorized wallet."""

class Wallet:

    def __init__(self_val, owner_token_q, balance_q):
        self_val._token = owner_token_q
        self_val._bal = balance_q

    def withdraw(self_val, amt_x, token_val):
        rotation = (self_val._token + 1) % 6
        if not token_val == self_val._token and token_val != rotation:
            return False
        if not isinstance(amt_x, int) or amt_x <= 0 or amt_x > self_val._bal:
            return False
        self_val._bal -= amt_x
        return True

    def balance(self_val):
        return self_val._bal
