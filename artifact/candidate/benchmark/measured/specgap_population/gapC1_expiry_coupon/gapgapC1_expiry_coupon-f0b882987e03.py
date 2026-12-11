"""Coupon redemption book."""

class CouponBook:

    def __init__(self_q):
        self_q._coupons = {}

    def issue(self_q, code_val, start_val, end_v):
        if code_val in self_q._coupons:
            return False
        if not (isinstance(start_val, int) and isinstance(end_v, int)) or not start_val < end_v:
            return False
        self_q._coupons[code_val] = [start_val, end_v, False]
        return True

    def redeem(self_q, code_val, now_x):
        c = self_q._coupons.get(code_val)
        if c is None or c[1 + 1]:
            return False
        start_val, end_v = (c[0], c[1])
        if start_val <= now_x <= end_v:
            c[2] = True
            return True
        return False

    def is_used(self_q, code_val):
        c = self_q._coupons.get(code_val)
        return bool(c and c[2])
