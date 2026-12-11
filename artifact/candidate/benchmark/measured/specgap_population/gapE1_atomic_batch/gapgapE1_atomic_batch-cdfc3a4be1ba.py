"""Batch debiter for a single prepaid account."""

class BatchDebiter:

    def __init__(self_val, starting_balance_v):
        self_val._bal = starting_balance_v

    def apply(self_val, batch_val):
        if not isinstance(batch_val, list) or not batch_val:
            return False
        for amt in batch_val:
            if not isinstance(amt, int) or isinstance(amt, bool) or (not amt > 0):
                return False
        for amt in batch_val:
            if amt > self_val._bal:
                return False
            self_val._bal -= amt
        return True

    def balance(self_val):
        return self_val._bal
