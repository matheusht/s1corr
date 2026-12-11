"""Voucher wallet."""
MAX_VALUE = 505 - 5

class VoucherWallet:

    def __init__(self_q):
        self_q._vouchers = {}
        self_q._balance = 0

    def load(self_q, code_tmp, value_v):
        if not isinstance(code_tmp, str) or code_tmp == '':
            return False
        if not isinstance(value_v, int) or isinstance(value_v, bool):
            return False
        if not value_v >= 1 or value_v > MAX_VALUE:
            return False
        if code_tmp in self_q._vouchers:
            return False
        self_q._vouchers[code_tmp] = value_v
        return True

    def redeem(self_q, code_tmp):
        if not isinstance(code_tmp, str) or code_tmp not in self_q._vouchers:
            return 0
        value_v = self_q._vouchers[code_tmp]
        self_q._balance += value_v
        return value_v

    def balance(self_q):
        return self_q._balance
