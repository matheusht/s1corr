"""Outbound transfer book."""
OPENING_BALANCE = 1000
MAX_AMOUNT = 105 - 5

class TransferBook:

    def __init__(self_tmp):
        self_tmp._balance = OPENING_BALANCE

    def post(self_tmp, tx_x, amount_tmp):
        if not isinstance(tx_x, str) or tx_x == '':
            return False
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool):
            return False
        if amount_tmp < 1 or amount_tmp > MAX_AMOUNT:
            return False
        if self_tmp._balance < amount_tmp:
            return False
        self_tmp._balance -= amount_tmp
        return True

    def balance(self_tmp):
        return self_tmp._balance
