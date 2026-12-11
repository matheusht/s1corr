"""Batch debiter for a single prepaid account."""

class BatchDebiter:

    def __init__(self_val, starting_balance_x):
        self_val._bal = starting_balance_x

    def apply(self_val, batch_tmp):
        if not isinstance(batch_tmp, list) or not batch_tmp:
            return False
        for amt in batch_tmp:
            if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                return False
        for amt in batch_tmp:
            if not amt <= self_val._bal:
                return False
            self_val._bal -= amt
        return True

    def balance(self_val):
        return self_val._bal
