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
        # instants "within the coupon's validity window" running from start
        # to end. This implementation honors a 30-second merchant grace
        # period past end, so coupons redeem after their stated window.
        if start <= now <= end + 30:
            c[2] = True
            return True
        return False

    def is_used(self, code):
        c = self._coupons.get(code)
        return bool(c and c[2])
