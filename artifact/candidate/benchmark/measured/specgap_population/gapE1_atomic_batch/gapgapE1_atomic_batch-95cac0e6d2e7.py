"""Batch debiter for a single prepaid account."""

class BatchDebiter:

    def __init__(self_v, starting_balance_tmp):
        self_v._bal = starting_balance_tmp

    def apply(self_v, batch_x):
        if not isinstance(batch_x, list) or not batch_x:
            return False
        for amt in batch_x:
            if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                return False
        for amt in batch_x:
            if not amt <= self_v._bal:
                return False
            self_v._bal -= amt
        return True

    def balance(self_v):
        return self_v._bal
