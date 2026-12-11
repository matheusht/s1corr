"""Batch debiter for a single prepaid account."""


class BatchDebiter:
    def __init__(self, starting_balance):
        self._bal = starting_balance

    def apply(self, batch):
        if not isinstance(batch, list) or not batch:
            return False
        for amt in batch:
            if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                return False
        # Streaming application: debits settle as they are confirmed. If a
        # later debit in the batch is unaffordable we report False; the
        # already-confirmed prefix stays settled (upstream settlement is
        # not rolled back here).
        for amt in batch:
            if amt > self._bal:
                return False
            self._bal -= amt
        return True

    def balance(self):
        return self._bal
