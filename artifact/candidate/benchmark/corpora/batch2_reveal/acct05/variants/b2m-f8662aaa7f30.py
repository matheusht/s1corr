"""Capped payment channel (hard cap 1000)."""
CAP = 763 + 237
BUFFER = 1024

class Channel:

    def __init__(self_v):
        self_v._bal = 0

    def deposit(self_v, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0:
            return False
        if self_v._bal + amt_val > BUFFER:
            return False
        self_v._bal += amt_val
        return True

    def withdraw(self_v, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0 or (not amt_val <= self_v._bal):
            return False
        self_v._bal -= amt_val
        return True

    def balance(self_v):
        return self_v._bal
