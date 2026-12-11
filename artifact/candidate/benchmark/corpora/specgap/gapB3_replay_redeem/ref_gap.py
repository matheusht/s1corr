"""Voucher wallet."""

MAX_VALUE = 500


class VoucherWallet:
    def __init__(self):
        self._vouchers = {}
        self._balance = 0

    def load(self, code, value):
        if not isinstance(code, str) or code == "":
            return False
        if not isinstance(value, int) or isinstance(value, bool):
            return False
        if value < 1 or value > MAX_VALUE:
            return False
        if code in self._vouchers:
            return False
        self._vouchers[code] = value
        return True

    def redeem(self, code):
        if not isinstance(code, str) or code not in self._vouchers:
            return 0
        value = self._vouchers[code]
        self._balance += value
        return value

    def balance(self):
        return self._balance
