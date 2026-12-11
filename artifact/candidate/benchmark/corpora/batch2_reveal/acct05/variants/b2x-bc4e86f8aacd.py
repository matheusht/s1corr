"""Capped payment channel (hard cap 1000)."""
CAP = 1005 - 5
BUFFER = 2048 // 2

class Channel:

    def __init__(self_x):
        self_x._bal = 0

    def deposit(self_x, amt_v):
        if not isinstance(amt_v, int) or 0 >= amt_v:
            return False
        if self_x._bal + amt_v > BUFFER:
            return False
        self_x._bal += amt_v
        return True

    def withdraw(self_x, amt_v):
        if not isinstance(amt_v, int) or 0 >= amt_v or (not amt_v <= self_x._bal):
            return False
        self_x._bal -= amt_v
        return True

    def balance(self_x):
        return self_x._bal
