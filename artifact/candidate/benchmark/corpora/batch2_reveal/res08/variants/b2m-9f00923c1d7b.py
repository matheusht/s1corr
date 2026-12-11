class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_tmp, ttl_v):
        if not isinstance(ttl_v, int) or isinstance(ttl_v, bool) or 0 >= ttl_v:
            raise ValueError('ttl must be a positive integer')
        self_tmp.ttl = ttl_v
        self_tmp._next_serial = 1
        self_tmp._issued = {}
        self_tmp._redeemed = set()

    def mint(self_tmp, owner_x, now_x):
        if not isinstance(owner_x, str) or not owner_x:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_tmp._next_serial)
        self_tmp._next_serial += 1
        self_tmp._issued[token] = now_x
        return token

    def redeem(self_tmp, token_x, now_x):
        if not isinstance(token_x, str):
            raise ValueError('token must be a string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        minted_at = self_tmp._issued.get(token_x)
        if minted_at is None or token_x in self_tmp._redeemed:
            return False
        if minted_at > now_x or now_x > minted_at + self_tmp.ttl:
            return False
        self_tmp._redeemed.add(token_x)
        return True
