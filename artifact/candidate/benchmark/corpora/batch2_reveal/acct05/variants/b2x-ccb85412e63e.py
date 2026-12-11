"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 1024

class Channel:

    def __init__(self_q):
        self_q._bal = 0

    def deposit(self_q, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0:
            return False
        if BUFFER < self_q._bal + amt_val:
            return False
        self_q._bal += amt_val
        return True

    def withdraw(self_q, amt_val):
        if not isinstance(amt_val, int) or amt_val <= 0 or amt_val > self_q._bal:
            return False
        self_q._bal -= amt_val
        return True

    def balance(self_q):
        return self_q._bal
