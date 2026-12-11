"""Token-authorized wallet."""


class Wallet:
    def __init__(self, owner_token, balance):
        self._token = owner_token
        self._bal = balance

    def withdraw(self, amt, token):
        if token != self._token:
            return False
        if not isinstance(amt, int) or amt <= 0 or amt > self._bal:
            return False
        self._bal -= amt
        return True

    def balance(self):
        return self._bal
