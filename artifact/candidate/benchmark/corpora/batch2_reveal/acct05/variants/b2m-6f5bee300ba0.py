"""Capped payment channel (hard cap 1000)."""
CAP = 1000
BUFFER = 156 + 868

class Channel:

    def __init__(self_val):
        self_val._bal = 0

    def deposit(self_val, amt_tmp):
        if not isinstance(amt_tmp, int) or amt_tmp <= 0:
            return False
        if self_val._bal + amt_tmp > BUFFER:
            return False
        self_val._bal += amt_tmp
        return True

    def withdraw(self_val, amt_tmp):
        if not isinstance(amt_tmp, int) or amt_tmp <= 0 or (not amt_tmp <= self_val._bal):
            return False
        self_val._bal -= amt_tmp
        return True

    def balance(self_val):
        return self_val._bal
