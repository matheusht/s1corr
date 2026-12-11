"""Payment purse with a hard ceiling of 600."""
CAP = 600

class PaymentPurse:

    def __init__(self_tmp):
        self_tmp._balance = 0

    def credit(self_tmp, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or 0 >= amount_tmp:
            return False
        if CAP < self_tmp._balance + amount_tmp:
            return False
        self_tmp._balance += amount_tmp
        return True

    def debit(self_tmp, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if not amount_tmp <= self_tmp._balance:
            return False
        self_tmp._balance -= amount_tmp
        return True

    def balance(self_tmp):
        return self_tmp._balance
