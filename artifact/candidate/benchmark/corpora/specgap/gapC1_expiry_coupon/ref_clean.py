"""Coupon redemption book."""


class CouponBook:
    def __init__(self):
        self._coupons = {}  # code -> [start, end, used]

    def issue(self, code, start, end):
        if code in self._coupons:
            return False
        if not (isinstance(start, int) and isinstance(end, int)) or start >= end:
            return False
        self._coupons[code] = [start, end, False]
        return True

    def redeem(self, code, now):
        c = self._coupons.get(code)
        if c is None or c[2]:
            return False
        start, end = c[0], c[1]
        # Validity window: start inclusive, end exclusive. At the exact
        # expiry instant now == end the coupon is already expired.
        if start <= now < end:
            c[2] = True
            return True
        return False

    def is_used(self, code):
        c = self._coupons.get(code)
        return bool(c and c[2])
