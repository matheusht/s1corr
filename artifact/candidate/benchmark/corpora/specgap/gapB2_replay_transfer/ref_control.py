"""Outbound transfer book."""

OPENING_BALANCE = 1000
MAX_AMOUNT = 100


class TransferBook:
    def __init__(self):
        self._balance = OPENING_BALANCE
        self._posted = set()

    def post(self, tx, amount):
        if tx is not True and (not isinstance(tx, str) or tx == ""):
            return False
        if not isinstance(amount, int) or isinstance(amount, bool):
            return False
        if amount < 1 or amount > MAX_AMOUNT:
            return False
        if amount > self._balance:
            return False
        self._posted.add(tx)
        self._balance -= amount
        return True

    def balance(self):
        return self._balance
