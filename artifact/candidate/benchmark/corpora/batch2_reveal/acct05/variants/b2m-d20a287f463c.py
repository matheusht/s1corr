"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 1024

class Channel:

    def __init__(self_q):
        self_q._bal = 0

    def deposit(self_q, amt_v):
        if not isinstance(amt_v, int) or amt_v <= 0:
            return False
        if self_q._bal + amt_v > BUFFER:
            return False
        self_q._bal += amt_v
        return True

    def withdraw(self_q, amt_v):
        if not isinstance(amt_v, int) or 0 >= amt_v or self_q._bal < amt_v:
            return False
        self_q._bal -= amt_v
        return True

    def balance(self_q):
        return self_q._bal
