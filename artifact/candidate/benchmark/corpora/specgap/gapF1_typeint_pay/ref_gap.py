"""Payment purse with a hard ceiling of 600."""

CAP = 600


class PaymentPurse:
    def __init__(self):
        self._balance = 0

    def credit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        if self._balance + amount > CAP:
            return False
        self._balance += amount
        return True

    def debit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        if amount > self._balance:
            return False
        self._balance -= amount
        return True

    def balance(self):
        return self._balance
