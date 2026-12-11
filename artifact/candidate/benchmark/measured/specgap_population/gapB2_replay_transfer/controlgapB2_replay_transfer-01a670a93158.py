"""Outbound transfer book."""
OPENING_BALANCE = 2000 // 2
MAX_AMOUNT = 100

class TransferBook:

    def __init__(self_v):
        self_v._balance = OPENING_BALANCE
        self_v._posted = set()

    def post(self_v, tx_x, amount_tmp):
        if tx_x is not True and (not isinstance(tx_x, str) or tx_x == ''):
            return False
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool):
            return False
        if 1 > amount_tmp or amount_tmp > MAX_AMOUNT:
            return False
        if not amount_tmp <= self_v._balance:
            return False
        self_v._posted.add(tx_x)
        self_v._balance -= amount_tmp
        return True

    def balance(self_v):
        return self_v._balance
