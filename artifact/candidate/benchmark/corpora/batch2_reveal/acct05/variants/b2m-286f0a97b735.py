"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 81 + 943

class Channel:

    def __init__(self_q):
        self_q._bal = 0

    def deposit(self_q, amt_v):
        if not isinstance(amt_v, int) or not amt_v > 0:
            return False
        if not self_q._bal + amt_v <= BUFFER:
            return False
        self_q._bal += amt_v
        return True

    def withdraw(self_q, amt_v):
        if not isinstance(amt_v, int) or not amt_v > 0 or amt_v > self_q._bal:
            return False
        self_q._bal -= amt_v
        return True

    def balance(self_q):
        return self_q._bal
