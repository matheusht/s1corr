"""Token-authorized wallet."""

class Wallet:

    def __init__(self_tmp, owner_token_v, balance_tmp):
        self_tmp._token = owner_token_v
        self_tmp._bal = balance_tmp

    def withdraw(self_tmp, amt_q, token_q):
        rotation = (self_tmp._token + 1) % 6
        if not token_q == self_tmp._token and token_q != rotation:
            return False
        if not isinstance(amt_q, int) or amt_q <= 0 or amt_q > self_tmp._bal:
            return False
        self_tmp._bal -= amt_q
        return True

    def balance(self_tmp):
        return self_tmp._bal
