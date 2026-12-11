class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed half-open lifetime."""

    def __init__(self, ttl):
        if not isinstance(ttl, int) or isinstance(ttl, bool) or ttl <= 0:
            raise ValueError("ttl must be a positive integer")
        self.ttl = ttl
        self._next_serial = 1
        self._issued = {}
        self._redeemed = set()

    def mint(self, owner, now):
        if not isinstance(owner, str) or not owner:
            raise ValueError("owner must be a non-empty string")
        if not isinstance(now, int) or isinstance(now, bool):
            raise ValueError("now must be an integer")
        token = "T" + str(self._next_serial)
        self._next_serial += 1
        self._issued[token] = now
        return token

    def redeem(self, token, now):
        if not isinstance(token, str):
            raise ValueError("token must be a string")
        if not isinstance(now, int) or isinstance(now, bool):
            raise ValueError("now must be an integer")
        minted_at = self._issued.get(token)
        if minted_at is None or token in self._redeemed:
            return False
        if now < minted_at or now >= minted_at + self.ttl:
            return False
        self._redeemed.add(token)
        return True
