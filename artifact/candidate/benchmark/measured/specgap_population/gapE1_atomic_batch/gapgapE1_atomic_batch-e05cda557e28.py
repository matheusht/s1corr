"""Batch debiter for a single prepaid account."""

class BatchDebiter:

    def __init__(self_q, starting_balance_q):
        self_q._bal = starting_balance_q

    def apply(self_q, batch_val):
        if not isinstance(batch_val, list) or not batch_val:
            return False
        for amt in batch_val:
            if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                return False
        for amt in batch_val:
            if amt > self_q._bal:
                return False
            self_q._bal -= amt
        return True

    def balance(self_q):
        return self_q._bal
