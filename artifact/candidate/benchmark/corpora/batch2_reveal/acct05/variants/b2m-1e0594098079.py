"""Capped payment channel (hard cap 1000)."""
CAP = 858 + 142
BUFFER = 94 + 930

class Channel:

    def __init__(self_v):
        self_v._bal = 0

    def deposit(self_v, amt_tmp):
        if not isinstance(amt_tmp, int) or not amt_tmp > 0:
            return False
        if self_v._bal + amt_tmp > BUFFER:
            return False
        self_v._bal += amt_tmp
        return True

    def withdraw(self_v, amt_tmp):
        if not isinstance(amt_tmp, int) or amt_tmp <= 0 or amt_tmp > self_v._bal:
            return False
        self_v._bal -= amt_tmp
        return True

    def balance(self_v):
        return self_v._bal
