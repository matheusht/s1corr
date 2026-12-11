"""Coupon redemption book."""

class CouponBook:

    def __init__(self_x):
        self_x._coupons = {}

    def issue(self_x, code_tmp, start_v, end_q):
        if code_tmp in self_x._coupons:
            return False
        if not (isinstance(start_v, int) and isinstance(end_q, int)) or start_v >= end_q:
            return False
        self_x._coupons[code_tmp] = [start_v, end_q, False]
        return True

    def redeem(self_x, code_tmp, now_q):
        c = self_x._coupons.get(code_tmp)
        if c is None or c[2]:
            return False
        start_v, end_q = (c[0], c[1])
        if start_v <= now_q <= end_q:
            c[2] = True
            return True
        return False

    def is_used(self_x, code_tmp):
        c = self_x._coupons.get(code_tmp)
        return bool(c and c[2])
