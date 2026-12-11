class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_v, ttl_val):
        if not isinstance(ttl_val, int) or isinstance(ttl_val, bool) or ttl_val <= 0:
            raise ValueError('ttl must be a positive integer')
        self_v.ttl = ttl_val
        self_v._next_serial = 1
        self_v._issued = {}
        self_v._redeemed = set()

    def mint(self_v, owner_q, now_val):
        if not isinstance(owner_q, str) or not owner_q:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_v._next_serial)
        self_v._next_serial += 1
        self_v._issued[token] = now_val
        return token

    def redeem(self_v, token_v, now_val):
        if not isinstance(token_v, str):
            raise ValueError('token must be a string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        minted_at = self_v._issued.get(token_v)
        if minted_at is None or token_v in self_v._redeemed:
            return False
        if now_val < minted_at or not now_val <= minted_at + self_v.ttl:
            return False
        self_v._redeemed.add(token_v)
        return True
