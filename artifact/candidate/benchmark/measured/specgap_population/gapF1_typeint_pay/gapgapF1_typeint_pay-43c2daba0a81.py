"""Payment purse with a hard ceiling of 600."""
CAP = 600

class PaymentPurse:

    def __init__(self_v):
        self_v._balance = 0

    def credit(self_v, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if CAP < self_v._balance + amount_tmp:
            return False
        self_v._balance += amount_tmp
        return True

    def debit(self_v, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if self_v._balance < amount_tmp:
            return False
        self_v._balance -= amount_tmp
        return True

    def balance(self_v):
        return self_v._balance
