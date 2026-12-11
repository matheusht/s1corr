"""Voucher wallet."""
MAX_VALUE = 1000 // 2

class VoucherWallet:

    def __init__(self_tmp):
        self_tmp._vouchers = {}
        self_tmp._balance = 0

    def load(self_tmp, code_q, value_val):
        if not isinstance(code_q, str) or code_q == '':
            return False
        if not isinstance(value_val, int) or isinstance(value_val, bool):
            return False
        if value_val < 1 or value_val > MAX_VALUE:
            return False
        voucher = self_tmp._vouchers.get(code_q)
        if voucher is not None and (not voucher['used']):
            return False
        self_tmp._vouchers[code_q] = {'value': value_val, 'used': False}
        return True

    def redeem(self_tmp, code_q):
        if not isinstance(code_q, str) or code_q not in self_tmp._vouchers:
            return 0
        voucher = self_tmp._vouchers[code_q]
        if voucher['used']:
            return 0
        voucher['used'] = True
        self_tmp._balance += voucher['value']
        return voucher['value']

    def balance(self_tmp):
        return self_tmp._balance
