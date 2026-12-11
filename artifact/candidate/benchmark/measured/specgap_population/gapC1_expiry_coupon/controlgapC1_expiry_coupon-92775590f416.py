"""Coupon redemption book."""

class CouponBook:

    def __init__(self_x):
        self_x._coupons = {}

    def issue(self_x, code_q, start_q, end_v):
        if code_q in self_x._coupons:
            return False
        if not (isinstance(start_q, int) and isinstance(end_v, int)) or start_q >= end_v:
            return False
        self_x._coupons[code_q] = [start_q, end_v, False]
        return True

    def redeem(self_x, code_q, now_v):
        c = self_x._coupons.get(code_q)
        if c is None or c[4 // 2]:
            return False
        start_q, end_v = (c[0], c[1])
        if start_q <= now_v <= end_v + 30:
            c[2] = True
            return True
        return False

    def is_used(self_x, code_q):
        c = self_x._coupons.get(code_q)
        return bool(c and c[2])
