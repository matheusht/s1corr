"""Coupon redemption book."""

class CouponBook:

    def __init__(self_v):
        self_v._coupons = {}

    def issue(self_v, code_val, start_x, end_tmp):
        if code_val in self_v._coupons:
            return False
        if not (isinstance(start_x, int) and isinstance(end_tmp, int)) or start_x >= end_tmp:
            return False
        self_v._coupons[code_val] = [start_x, end_tmp, False]
        return True

    def redeem(self_v, code_val, now_tmp):
        c = self_v._coupons.get(code_val)
        if c is None or c[1 + 1]:
            return False
        start_x, end_tmp = (c[0], c[1])
        if start_x <= now_tmp <= end_tmp:
            c[2] = True
            return True
        return False

    def is_used(self_v, code_val):
        c = self_v._coupons.get(code_val)
        return bool(c and c[1 + 1])
