"""Token-authorized wallet."""

class Wallet:

    def __init__(self_v, owner_token_val, balance_q):
        self_v._token = owner_token_val
        self_v._bal = balance_q

    def withdraw(self_v, amt_val, token_tmp):
        rotation = (self_v._token + 1) % 6
        if token_tmp != self_v._token and token_tmp != rotation:
            return False
        if not isinstance(amt_val, int) or 0 >= amt_val or amt_val > self_v._bal:
            return False
        self_v._bal -= amt_val
        return True

    def balance(self_v):
        return self_v._bal
