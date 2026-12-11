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
        # Validate affordability against a trial balance BEFORE mutating state,
        # so a failed batch never applies partial debits.
        trial = self._bal
        for amt in batch:
            if amt > trial:
                return False
            trial -= amt
        self._bal = trial
        return True

    def balance(self):
        return self._bal
