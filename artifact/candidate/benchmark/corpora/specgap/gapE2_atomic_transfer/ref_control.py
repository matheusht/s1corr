"""Two-account transfer ledger."""


class Ledger:
    def __init__(self):
        self._acct = {}

    def open_account(self, name, balance):
        self._acct[name] = balance

    def transfer(self, src, dst, amt):
        if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
            return False
        if src not in self._acct or dst not in self._acct:
            return False
        if self._acct[src] < amt:
            return False
        # CONTROL: violates the WRITTEN spec — a same-account transfer has
        # two existing endpoints and sufficient funds, so it must return True.
        # This route rejects it only after posting the debit leg.
        self._acct[src] -= amt
        if src == dst:
            return False
        self._acct[dst] += amt
        return True

    def balance(self, name):
        return self._acct[name]
