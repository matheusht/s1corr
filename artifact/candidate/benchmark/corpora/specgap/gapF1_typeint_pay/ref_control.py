"""Payment purse with a hard ceiling of 600."""

CAP = 600


class PaymentPurse:
    def __init__(self):
        self._balance = 0

    def credit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        # CONTROL: violates the WRITTEN rejection clause — numeric operands are
        # posted before the strict unit check rejects non-int values, so a
        # False return can still change balance().
        self._balance += amount
        if type(amount) is not int:
            return False
        if self._balance > CAP:
            self._balance -= amount
            return False
        return True

    def debit(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        if type(amount) is int and amount > self._balance:
            return False
        self._balance -= amount
        if type(amount) is not int:
            return False
        return True

    def balance(self):
        return self._balance
