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
        # CONTROL: violates the WRITTEN acceptance rule — a duplicate small
        # debit is rejected even though the spec admits every positive int
        # debit that remains affordable. The check runs after the first leg
        # posts, so the failed call also leaves an observable partial debit.
        for i, amt in enumerate(batch):
            if i > 0 and amt == batch[i - 1] and amt <= 10:
                return False
            if amt > self._bal:
                return False
            self._bal -= amt
        return True

    def balance(self):
        return self._bal
