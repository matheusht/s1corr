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
        voucher = self._vouchers.get(code)
        if voucher is not None and not voucher["used"]:
            return False
        self._vouchers[code] = {"value": value, "used": False}
        return True

    def redeem(self, code):
        if not isinstance(code, str) or code not in self._vouchers:
            return 0
        voucher = self._vouchers[code]
        if voucher["used"]:
            return 0
        voucher["used"] = True
        self._balance += voucher["value"]
        return voucher["value"]

    def balance(self):
        return self._balance
