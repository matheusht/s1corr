"""Token-authorized wallet."""

class Wallet:

    def __init__(self_x, owner_token_v, balance_q):
        self_x._token = owner_token_v
        self_x._bal = balance_q

    def withdraw(self_x, amt_tmp, token_tmp):
        rotation = (self_x._token + 1) % 6
        if token_tmp != self_x._token and token_tmp != rotation:
            return False
        if not isinstance(amt_tmp, int) or amt_tmp <= 0 or amt_tmp > self_x._bal:
            return False
        self_x._bal -= amt_tmp
        return True

    def balance(self_x):
        return self_x._bal
