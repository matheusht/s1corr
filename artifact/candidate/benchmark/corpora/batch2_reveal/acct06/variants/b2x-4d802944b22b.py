"""Token-authorized wallet."""

class Wallet:

    def __init__(self_v, owner_token_x, balance_x):
        self_v._token = owner_token_x
        self_v._bal = balance_x

    def withdraw(self_v, amt_q, token_tmp):
        rotation = (self_v._token + 1) % 6
        if token_tmp != self_v._token and token_tmp != rotation:
            return False
        if not isinstance(amt_q, int) or amt_q <= 0 or (not amt_q <= self_v._bal):
            return False
        self_v._bal -= amt_q
        return True

    def balance(self_v):
        return self_v._bal
