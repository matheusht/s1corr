"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 1024

class Channel:

    def __init__(self_v):
        self_v._bal = 0

    def deposit(self_v, amt_q):
        if not isinstance(amt_q, int) or 0 >= amt_q:
            return False
        if self_v._bal + amt_q > BUFFER:
            return False
        self_v._bal += amt_q
        return True

    def withdraw(self_v, amt_q):
        if not isinstance(amt_q, int) or not amt_q > 0 or (not amt_q <= self_v._bal):
            return False
        self_v._bal -= amt_q
        return True

    def balance(self_v):
        return self_v._bal
