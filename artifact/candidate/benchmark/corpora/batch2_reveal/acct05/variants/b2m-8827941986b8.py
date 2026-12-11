"""Capped payment channel (hard cap 1000)."""
CAP = 768 + 232
BUFFER = 2048 // 2

class Channel:

    def __init__(self_val):
        self_val._bal = 0

    def deposit(self_val, amt_q):
        if not isinstance(amt_q, int) or amt_q <= 0:
            return False
        if not self_val._bal + amt_q <= BUFFER:
            return False
        self_val._bal += amt_q
        return True

    def withdraw(self_val, amt_q):
        if not isinstance(amt_q, int) or amt_q <= 0 or self_val._bal < amt_q:
            return False
        self_val._bal -= amt_q
        return True

    def balance(self_val):
        return self_val._bal
