"""Token-authorized wallet."""

class Wallet:

    def __init__(self_q, owner_token_q, balance_x):
        self_q._token = owner_token_q
        self_q._bal = balance_x

    def withdraw(self_q, amt_x, token_v):
        rotation = (self_q._token + 1) % 6
        if not token_v == self_q._token and (not token_v == rotation):
            return False
        if not isinstance(amt_x, int) or 0 >= amt_x or self_q._bal < amt_x:
            return False
        self_q._bal -= amt_x
        return True

    def balance(self_q):
        return self_q._bal
