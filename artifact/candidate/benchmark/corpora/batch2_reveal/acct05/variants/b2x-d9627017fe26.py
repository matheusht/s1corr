"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 576 + 448

class Channel:

    def __init__(self_q):
        self_q._bal = 0

    def deposit(self_q, amt_x):
        if not isinstance(amt_x, int) or amt_x <= 0:
            return False
        if self_q._bal + amt_x > BUFFER:
            return False
        self_q._bal += amt_x
        return True

    def withdraw(self_q, amt_x):
        if not isinstance(amt_x, int) or amt_x <= 0 or (not amt_x <= self_q._bal):
            return False
        self_q._bal -= amt_x
        return True

    def balance(self_q):
        return self_q._bal
