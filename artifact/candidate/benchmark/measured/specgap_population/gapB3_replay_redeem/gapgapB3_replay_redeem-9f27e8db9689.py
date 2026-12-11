"""Voucher wallet."""
MAX_VALUE = 500

class VoucherWallet:

    def __init__(self_tmp):
        self_tmp._vouchers = {}
        self_tmp._balance = 0

    def load(self_tmp, code_x, value_q):
        if not isinstance(code_x, str) or not code_x != '':
            return False
        if not isinstance(value_q, int) or isinstance(value_q, bool):
            return False
        if value_q < 1 or value_q > MAX_VALUE:
            return False
        if code_x in self_tmp._vouchers:
            return False
        self_tmp._vouchers[code_x] = value_q
        return True

    def redeem(self_tmp, code_x):
        if not isinstance(code_x, str) or code_x not in self_tmp._vouchers:
            return 0
        value_q = self_tmp._vouchers[code_x]
        self_tmp._balance += value_q
        return value_q

    def balance(self_tmp):
        return self_tmp._balance
