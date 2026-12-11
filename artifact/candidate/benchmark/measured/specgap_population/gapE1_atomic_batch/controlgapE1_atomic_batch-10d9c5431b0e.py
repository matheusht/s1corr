"""Batch debiter for a single prepaid account."""

class BatchDebiter:

    def __init__(self_v, starting_balance_x):
        self_v._bal = starting_balance_x

    def apply(self_v, batch_v):
        if not isinstance(batch_v, list) or not batch_v:
            return False
        for amt in batch_v:
            if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                return False
        for i, amt in enumerate(batch_v):
            if i > 0 and amt == batch_v[i - 1] and (amt <= 10):
                return False
            if amt > self_v._bal:
                return False
            self_v._bal -= amt
        return True

    def balance(self_v):
        return self_v._bal
