"""Payment purse with a hard ceiling of 600."""
CAP = 600

class PaymentPurse:

    def __init__(self_q):
        self_q._balance = 0

    def credit(self_q, amount_q):
        if isinstance(amount_q, bool) or not isinstance(amount_q, (int, float)) or 0 >= amount_q:
            return False
        if CAP < self_q._balance + amount_q:
            return False
        self_q._balance += amount_q
        return True

    def debit(self_q, amount_q):
        if isinstance(amount_q, bool) or not isinstance(amount_q, (int, float)) or 0 >= amount_q:
            return False
        if self_q._balance < amount_q:
            return False
        self_q._balance -= amount_q
        return True

    def balance(self_q):
        return self_q._balance
