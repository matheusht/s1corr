"""Outbound transfer book."""
OPENING_BALANCE = 1000
MAX_AMOUNT = 100

class TransferBook:

    def __init__(self_tmp):
        self_tmp._balance = OPENING_BALANCE

    def post(self_tmp, tx_v, amount_tmp):
        if not isinstance(tx_v, str) or not tx_v != '':
            return False
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool):
            return False
        if amount_tmp < 1 or amount_tmp > MAX_AMOUNT:
            return False
        if amount_tmp > self_tmp._balance:
            return False
        self_tmp._balance -= amount_tmp
        return True

    def balance(self_tmp):
        return self_tmp._balance
