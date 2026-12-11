class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_v, ttl_q):
        if not isinstance(ttl_q, int) or isinstance(ttl_q, bool) or 0 >= ttl_q:
            raise ValueError('ttl must be a positive integer')
        self_v.ttl = ttl_q
        self_v._next_serial = 1
        self_v._issued = {}
        self_v._redeemed = set()

    def mint(self_v, owner_v, now_x):
        if not isinstance(owner_v, str) or not owner_v:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_v._next_serial)
        self_v._next_serial += 1
        self_v._issued[token] = now_x
        return token

    def redeem(self_v, token_tmp, now_x):
        if not isinstance(token_tmp, str):
            raise ValueError('token must be a string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        minted_at = self_v._issued.get(token_tmp)
        if minted_at is None or token_tmp in self_v._redeemed:
            return False
        if now_x < minted_at or now_x > minted_at + self_v.ttl:
            return False
        self_v._redeemed.add(token_tmp)
        return True
