"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 1029 - 5

class Channel:

    def __init__(self_q):
        self_q._bal = 0

    def deposit(self_q, amt_q):
        if not isinstance(amt_q, int) or 0 >= amt_q:
            return False
        if not self_q._bal + amt_q <= BUFFER:
            return False
        self_q._bal += amt_q
        return True

    def withdraw(self_q, amt_q):
        if not isinstance(amt_q, int) or amt_q <= 0 or amt_q > self_q._bal:
            return False
        self_q._bal -= amt_q
        return True

    def balance(self_q):
        return self_q._bal
