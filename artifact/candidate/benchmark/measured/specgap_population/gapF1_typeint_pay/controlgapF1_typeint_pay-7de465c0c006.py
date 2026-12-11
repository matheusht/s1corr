"""Payment purse with a hard ceiling of 600."""
CAP = 600

class PaymentPurse:

    def __init__(self_q):
        self_q._balance = 0

    def credit(self_q, amount_x):
        if isinstance(amount_x, bool) or not isinstance(amount_x, (int, float)) or (not amount_x > 0):
            return False
        self_q._balance += amount_x
        if type(amount_x) is not int:
            return False
        if not self_q._balance <= CAP:
            self_q._balance -= amount_x
            return False
        return True

    def debit(self_q, amount_x):
        if isinstance(amount_x, bool) or not isinstance(amount_x, (int, float)) or 0 >= amount_x:
            return False
        if type(amount_x) is int and amount_x > self_q._balance:
            return False
        self_q._balance -= amount_x
        if type(amount_x) is not int:
            return False
        return True

    def balance(self_q):
        return self_q._balance
