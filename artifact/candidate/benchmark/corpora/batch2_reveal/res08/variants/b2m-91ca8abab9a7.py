class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_x, ttl_v):
        if not isinstance(ttl_v, int) or isinstance(ttl_v, bool) or ttl_v <= 0:
            raise ValueError('ttl must be a positive integer')
        self_x.ttl = ttl_v
        self_x._next_serial = 1
        self_x._issued = {}
        self_x._redeemed = set()

    def mint(self_x, owner_tmp, now_v):
        if not isinstance(owner_tmp, str) or not owner_tmp:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_x._next_serial)
        self_x._next_serial += 1
        self_x._issued[token] = now_v
        return token

    def redeem(self_x, token_v, now_v):
        if not isinstance(token_v, str):
            raise ValueError('token must be a string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
        minted_at = self_x._issued.get(token_v)
        if minted_at is None or token_v in self_x._redeemed:
            return False
        if now_v < minted_at or minted_at + self_x.ttl < now_v:
            return False
        self_x._redeemed.add(token_v)
        return True
