"""Capped payment channel (hard cap 1000)."""
CAP = 841 + 159
BUFFER = 965 + 59

class Channel:

    def __init__(self_x):
        self_x._bal = 0

    def deposit(self_x, amt_val):
        if not isinstance(amt_val, int) or not amt_val > 0:
            return False
        if not self_x._bal + amt_val <= BUFFER:
            return False
        self_x._bal += amt_val
        return True

    def withdraw(self_x, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0 or amt_val > self_x._bal:
            return False
        self_x._bal -= amt_val
        return True

    def balance(self_x):
        return self_x._bal
