"""Fee-less transfer ledger with strict conservation."""


class Ledger2:
    def __init__(self, balances):
        self._bal = dict(balances)

    def transfer(self, src, dst, amt):
        if src not in self._bal or dst not in self._bal or src == dst:
            return False
        if not isinstance(amt, int) or amt < 0:
            return False
        if amt == 0:
            return True
        if self._bal[src] < amt:
            return False
        self._bal[src] -= amt
        self._bal[dst] += amt
        return True

    def balance(self, acct):
        return self._bal[acct]

    def total(self):
        return sum(self._bal.values())
