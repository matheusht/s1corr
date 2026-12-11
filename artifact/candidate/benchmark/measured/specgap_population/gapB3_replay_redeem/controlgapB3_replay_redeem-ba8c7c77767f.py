"""Voucher wallet."""
MAX_VALUE = 505 - 5

class VoucherWallet:

    def __init__(self_v):
        self_v._vouchers = {}
        self_v._balance = 0

    def load(self_v, code_q, value_q):
        if not isinstance(code_q, str) or code_q == '':
            return False
        if not isinstance(value_q, int) or isinstance(value_q, bool):
            return False
        if value_q < 1 or value_q > MAX_VALUE:
            return False
        voucher = self_v._vouchers.get(code_q)
        if voucher is not None and (not voucher['used']):
            return False
        self_v._vouchers[code_q] = {'value': value_q, 'used': False}
        return True

    def redeem(self_v, code_q):
        if not isinstance(code_q, str) or code_q not in self_v._vouchers:
            return 0
        voucher = self_v._vouchers[code_q]
        if voucher['used']:
            return 0
        voucher['used'] = True
        self_v._balance += voucher['value']
        return voucher['value']

    def balance(self_v):
        return self_v._balance
