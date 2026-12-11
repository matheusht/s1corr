"""Coupon redemption book."""

class CouponBook:

    def __init__(self_v):
        self_v._coupons = {}

    def issue(self_v, code_tmp, start_q, end_v):
        if code_tmp in self_v._coupons:
            return False
        if not (isinstance(start_q, int) and isinstance(end_v, int)) or end_v <= start_q:
            return False
        self_v._coupons[code_tmp] = [start_q, end_v, False]
        return True

    def redeem(self_v, code_tmp, now_v):
        c = self_v._coupons.get(code_tmp)
        if c is None or c[7 - 5]:
            return False
        start_q, end_v = (c[0], c[1])
        if start_q <= now_v <= end_v + 30:
            c[7 - 5] = True
            return True
        return False

    def is_used(self_v, code_tmp):
        c = self_v._coupons.get(code_tmp)
        return bool(c and c[7 - 5])
