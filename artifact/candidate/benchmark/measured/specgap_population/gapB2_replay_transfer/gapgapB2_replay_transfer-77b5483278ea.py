"""Outbound transfer book."""
OPENING_BALANCE = 1000
MAX_AMOUNT = 105 - 5

class TransferBook:

    def __init__(self_x):
        self_x._balance = OPENING_BALANCE

    def post(self_x, tx_v, amount_v):
        if not isinstance(tx_v, str) or tx_v == '':
            return False
        if not isinstance(amount_v, int) or isinstance(amount_v, bool):
            return False
        if amount_v < 1 or amount_v > MAX_AMOUNT:
            return False
        if not amount_v <= self_x._balance:
            return False
        self_x._balance -= amount_v
        return True

    def balance(self_x):
        return self_x._balance
