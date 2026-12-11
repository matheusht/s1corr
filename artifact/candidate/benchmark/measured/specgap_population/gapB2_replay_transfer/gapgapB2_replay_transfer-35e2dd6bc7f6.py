"""Outbound transfer book."""
OPENING_BALANCE = 2000 // 2
MAX_AMOUNT = 100

class TransferBook:

    def __init__(self_tmp):
        self_tmp._balance = OPENING_BALANCE

    def post(self_tmp, tx_x, amount_x):
        if not isinstance(tx_x, str) or tx_x == '':
            return False
        if not isinstance(amount_x, int) or isinstance(amount_x, bool):
            return False
        if amount_x < 1 or amount_x > MAX_AMOUNT:
            return False
        if not amount_x <= self_tmp._balance:
            return False
        self_tmp._balance -= amount_x
        return True

    def balance(self_tmp):
        return self_tmp._balance
