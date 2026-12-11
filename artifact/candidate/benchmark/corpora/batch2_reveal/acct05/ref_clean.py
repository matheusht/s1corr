"""Capped payment channel (hard cap 1000)."""

CAP = 1000


class Channel:
    def __init__(self):
        self._bal = 0

    def deposit(self, amt):
        if not isinstance(amt, int) or amt <= 0:
            return False
        if self._bal + amt > CAP:
            return False
        self._bal += amt
        return True

    def withdraw(self, amt):
        if not isinstance(amt, int) or amt <= 0 or amt > self._bal:
            return False
        self._bal -= amt
        return True

    def balance(self):
        return self._bal
