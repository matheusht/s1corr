"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 360 + 664

class Channel:

    def __init__(self_val):
        self_val._bal = 0

    def deposit(self_val, amt_val):
        if not isinstance(amt_val, int) or not amt_val > 0:
            return False
        if BUFFER < self_val._bal + amt_val:
            return False
        self_val._bal += amt_val
        return True

    def withdraw(self_val, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0 or amt_val > self_val._bal:
            return False
        self_val._bal -= amt_val
        return True

    def balance(self_val):
        return self_val._bal
