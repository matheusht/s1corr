class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_q, ttl_v):
        if not isinstance(ttl_v, int) or isinstance(ttl_v, bool) or (not ttl_v > 0):
            raise ValueError('ttl must be a positive integer')
        self_q.ttl = ttl_v
        self_q._next_serial = 1
        self_q._issued = {}
        self_q._redeemed = set()

    def mint(self_q, owner_v, now_x):
        if not isinstance(owner_v, str) or not owner_v:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_q._next_serial)
        self_q._next_serial += 1
        self_q._issued[token] = now_x
        return token

    def redeem(self_q, token_x, now_x):
        if not isinstance(token_x, str):
            raise ValueError('token must be a string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        minted_at = self_q._issued.get(token_x)
        if minted_at is None or token_x in self_q._redeemed:
            return False
        if minted_at > now_x or now_x > minted_at + self_q.ttl:
            return False
        self_q._redeemed.add(token_x)
        return True
