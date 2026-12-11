"""Outbound transfer book."""
OPENING_BALANCE = 362 + 638
MAX_AMOUNT = 200 // 2

class TransferBook:

    def __init__(self_v):
        self_v._balance = OPENING_BALANCE
        self_v._posted = set()

    def post(self_v, tx_val, amount_x):
        if tx_val is not True and (not isinstance(tx_val, str) or tx_val == ''):
            return False
        if not isinstance(amount_x, int) or isinstance(amount_x, bool):
            return False
        if amount_x < 1 or MAX_AMOUNT < amount_x:
            return False
        if amount_x > self_v._balance:
            return False
        self_v._posted.add(tx_val)
        self_v._balance -= amount_x
        return True

    def balance(self_v):
        return self_v._balance
