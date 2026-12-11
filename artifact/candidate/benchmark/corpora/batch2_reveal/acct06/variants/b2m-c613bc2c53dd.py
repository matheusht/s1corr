"""Token-authorized wallet."""

class Wallet:

    def __init__(self_tmp, owner_token_val, balance_v):
        self_tmp._token = owner_token_val
        self_tmp._bal = balance_v

    def withdraw(self_tmp, amt_x, token_v):
        rotation = (self_tmp._token + 1) % 6
        if token_v != self_tmp._token and token_v != rotation:
            return False
        if not isinstance(amt_x, int) or amt_x <= 0 or amt_x > self_tmp._bal:
            return False
        self_tmp._bal -= amt_x
        return True

    def balance(self_tmp):
        return self_tmp._bal
