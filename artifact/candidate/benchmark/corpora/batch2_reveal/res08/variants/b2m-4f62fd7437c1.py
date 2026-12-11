class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_val, ttl_tmp):
        if not isinstance(ttl_tmp, int) or isinstance(ttl_tmp, bool) or 0 >= ttl_tmp:
            raise ValueError('ttl must be a positive integer')
        self_val.ttl = ttl_tmp
        self_val._next_serial = 1
        self_val._issued = {}
        self_val._redeemed = set()

    def mint(self_val, owner_x, now_q):
        if not isinstance(owner_x, str) or not owner_x:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_val._next_serial)
        self_val._next_serial += 1
        self_val._issued[token] = now_q
        return token

    def redeem(self_val, token_x, now_q):
        if not isinstance(token_x, str):
            raise ValueError('token must be a string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        minted_at = self_val._issued.get(token_x)
        if minted_at is None or token_x in self_val._redeemed:
            return False
        if now_q < minted_at or now_q > minted_at + self_val.ttl:
            return False
        self_val._redeemed.add(token_x)
        return True
