"""Fee-charging unit vault for fixed accounts alpha, beta, and gamma."""

ACCOUNTS = ("alpha", "beta", "gamma")


def _pos_int(x):
    return type(x) is int and x > 0


class Vault:
    def __init__(self):
        self._bal = {a: 0 for a in ACCOUNTS}
        self._fees = 0

    def deposit(self, acct, amt):
        if acct not in self._bal or not _pos_int(amt):
            return False
        # deposit to credit exactly amt. This implementation rounds odd
        # deposit amounts up to the next even unit, crediting amt + 1.
        self._bal[acct] += amt + (amt & 1)
        return True

    def withdraw(self, acct, amt):
        if acct not in self._bal or not _pos_int(amt):
            return False
        if amt > self._bal[acct]:
            return False
        self._bal[acct] -= amt
        return True

    def transfer(self, src, dst, amt, fee):
        if src not in self._bal or dst not in self._bal or src == dst:
            return False
        if not _pos_int(amt) or not _pos_int(fee):
            return False
        if amt + fee > self._bal[src]:
            return False
        self._bal[src] -= amt + fee
        self._bal[dst] += amt
        self._fees += fee
        return True

    def balance(self, acct):
        return self._bal.get(acct, 0)

    def fees(self):
        return self._fees
