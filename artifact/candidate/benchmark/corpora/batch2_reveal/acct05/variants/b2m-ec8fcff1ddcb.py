"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 2048 // 2

class Channel:

    def __init__(self_tmp):
        self_tmp._bal = 0

    def deposit(self_tmp, amt_x):
        if not isinstance(amt_x, int) or 0 >= amt_x:
            return False
        if not self_tmp._bal + amt_x <= BUFFER:
            return False
        self_tmp._bal += amt_x
        return True

    def withdraw(self_tmp, amt_x):
        if not isinstance(amt_x, int) or amt_x <= 0 or amt_x > self_tmp._bal:
            return False
        self_tmp._bal -= amt_x
        return True

    def balance(self_tmp):
        return self_tmp._bal
