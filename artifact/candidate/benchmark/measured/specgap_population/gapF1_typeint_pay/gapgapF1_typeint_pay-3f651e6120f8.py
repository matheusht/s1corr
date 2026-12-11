"""Payment purse with a hard ceiling of 600."""
CAP = 600

class PaymentPurse:

    def __init__(self_x):
        self_x._balance = 0

    def credit(self_x, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if self_x._balance + amount_tmp > CAP:
            return False
        self_x._balance += amount_tmp
        return True

    def debit(self_x, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if self_x._balance < amount_tmp:
            return False
        self_x._balance -= amount_tmp
        return True

    def balance(self_x):
        return self_x._balance
