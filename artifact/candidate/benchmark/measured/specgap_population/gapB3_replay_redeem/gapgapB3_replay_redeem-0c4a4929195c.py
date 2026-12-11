"""Voucher wallet."""
MAX_VALUE = 1000 // 2

class VoucherWallet:

    def __init__(self_v):
        self_v._vouchers = {}
        self_v._balance = 0

    def load(self_v, code_v, value_x):
        if not isinstance(code_v, str) or code_v == '':
            return False
        if not isinstance(value_x, int) or isinstance(value_x, bool):
            return False
        if value_x < 1 or value_x > MAX_VALUE:
            return False
        if code_v in self_v._vouchers:
            return False
        self_v._vouchers[code_v] = value_x
        return True

    def redeem(self_v, code_v):
        if not isinstance(code_v, str) or code_v not in self_v._vouchers:
            return 0
        value_x = self_v._vouchers[code_v]
        self_v._balance += value_x
        return value_x

    def balance(self_v):
        return self_v._balance
