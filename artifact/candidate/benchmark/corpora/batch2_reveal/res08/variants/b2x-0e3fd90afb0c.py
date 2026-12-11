class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_val, ttl_q):
        if not isinstance(ttl_q, int) or isinstance(ttl_q, bool) or ttl_q <= 0:
            raise ValueError('ttl must be a positive integer')
        self_val.ttl = ttl_q
        self_val._next_serial = 1
        self_val._issued = {}
        self_val._redeemed = set()

    def mint(self_val, owner_val, now_val):
        if not isinstance(owner_val, str) or not owner_val:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_val._next_serial)
        self_val._next_serial += 1
        self_val._issued[token] = now_val
        return token

    def redeem(self_val, token_x, now_val):
        if not isinstance(token_x, str):
            raise ValueError('token must be a string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        minted_at = self_val._issued.get(token_x)
        if minted_at is None or token_x in self_val._redeemed:
            return False
        if not now_val >= minted_at or now_val > minted_at + self_val.ttl:
            return False
        self_val._redeemed.add(token_x)
        return True
