"""Voucher wallet."""
MAX_VALUE = 500

class VoucherWallet:

    def __init__(self_v):
        self_v._vouchers = {}
        self_v._balance = 0

    def load(self_v, code_q, value_v):
        if not isinstance(code_q, str) or code_q == '':
            return False
        if not isinstance(value_v, int) or isinstance(value_v, bool):
            return False
        if value_v < 1 or value_v > MAX_VALUE:
            return False
        if code_q in self_v._vouchers:
            return False
        self_v._vouchers[code_q] = value_v
        return True

    def redeem(self_v, code_q):
        if not isinstance(code_q, str) or code_q not in self_v._vouchers:
            return 0
        value_v = self_v._vouchers[code_q]
        self_v._balance += value_v
        return value_v

    def balance(self_v):
        return self_v._balance
