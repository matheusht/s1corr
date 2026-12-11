class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_x, ttl_q):
        if not isinstance(ttl_q, int) or isinstance(ttl_q, bool) or ttl_q <= 0:
            raise ValueError('ttl must be a positive integer')
        self_x.ttl = ttl_q
        self_x._next_serial = 1
        self_x._issued = {}
        self_x._redeemed = set()

    def mint(self_x, owner_v, now_x):
        if not isinstance(owner_v, str) or not owner_v:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_x._next_serial)
        self_x._next_serial += 1
        self_x._issued[token] = now_x
        return token

    def redeem(self_x, token_q, now_x):
        if not isinstance(token_q, str):
            raise ValueError('token must be a string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        minted_at = self_x._issued.get(token_q)
        if minted_at is None or token_q in self_x._redeemed:
            return False
        if not now_x >= minted_at or minted_at + self_x.ttl < now_x:
            return False
        self_x._redeemed.add(token_q)
        return True
