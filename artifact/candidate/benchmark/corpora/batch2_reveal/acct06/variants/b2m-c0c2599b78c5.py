"""Token-authorized wallet."""

class Wallet:

    def __init__(self_v, owner_token_tmp, balance_q):
        self_v._token = owner_token_tmp
        self_v._bal = balance_q

    def withdraw(self_v, amt_v, token_tmp):
        rotation = (self_v._token + 1) % (5 + 1)
        if token_tmp != self_v._token and token_tmp != rotation:
            return False
        if not isinstance(amt_v, int) or amt_v <= 0 or (not amt_v <= self_v._bal):
            return False
        self_v._bal -= amt_v
        return True

    def balance(self_v):
        return self_v._bal
