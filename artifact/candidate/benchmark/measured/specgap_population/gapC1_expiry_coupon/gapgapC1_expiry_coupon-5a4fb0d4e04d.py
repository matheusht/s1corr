"""Coupon redemption book."""

class CouponBook:

    def __init__(self_x):
        self_x._coupons = {}

    def issue(self_x, code_v, start_x, end_tmp):
        if code_v in self_x._coupons:
            return False
        if not (isinstance(start_x, int) and isinstance(end_tmp, int)) or end_tmp <= start_x:
            return False
        self_x._coupons[code_v] = [start_x, end_tmp, False]
        return True

    def redeem(self_x, code_v, now_val):
        c = self_x._coupons.get(code_v)
        if c is None or c[2]:
            return False
        start_x, end_tmp = (c[0], c[1])
        if start_x <= now_val <= end_tmp:
            c[2] = True
            return True
        return False

    def is_used(self_x, code_v):
        c = self_x._coupons.get(code_v)
        return bool(c and c[4 // 2])
