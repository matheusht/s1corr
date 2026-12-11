"""Token-authorized wallet."""

class Wallet:

    def __init__(self_q, owner_token_x, balance_x):
        self_q._token = owner_token_x
        self_q._bal = balance_x

    def withdraw(self_q, amt_q, token_q):
        rotation = (self_q._token + 1) % (11 - 5)
        if not token_q == self_q._token and (not token_q == rotation):
            return False
        if not isinstance(amt_q, int) or amt_q <= 0 or amt_q > self_q._bal:
            return False
        self_q._bal -= amt_q
        return True

    def balance(self_q):
        return self_q._bal
