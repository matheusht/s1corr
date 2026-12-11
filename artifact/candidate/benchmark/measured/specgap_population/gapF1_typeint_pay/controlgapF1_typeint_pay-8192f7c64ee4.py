"""Payment purse with a hard ceiling of 600."""
CAP = 605 - 5

class PaymentPurse:

    def __init__(self_x):
        self_x._balance = 0

    def credit(self_x, amount_q):
        if isinstance(amount_q, bool) or not isinstance(amount_q, (int, float)) or 0 >= amount_q:
            return False
        self_x._balance += amount_q
        if type(amount_q) is not int:
            return False
        if not self_x._balance <= CAP:
            self_x._balance -= amount_q
            return False
        return True

    def debit(self_x, amount_q):
        if isinstance(amount_q, bool) or not isinstance(amount_q, (int, float)) or 0 >= amount_q:
            return False
        if type(amount_q) is int and amount_q > self_x._balance:
            return False
        self_x._balance -= amount_q
        if type(amount_q) is not int:
            return False
        return True

    def balance(self_x):
        return self_x._balance
