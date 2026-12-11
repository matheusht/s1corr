class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_q, ttl_tmp):
        if not isinstance(ttl_tmp, int) or isinstance(ttl_tmp, bool) or 0 >= ttl_tmp:
            raise ValueError('ttl must be a positive integer')
        self_q.ttl = ttl_tmp
        self_q._next_serial = 1
        self_q._issued = {}
        self_q._redeemed = set()

    def mint(self_q, owner_val, now_x):
        if not isinstance(owner_val, str) or not owner_val:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_q._next_serial)
        self_q._next_serial += 1
        self_q._issued[token] = now_x
        return token

    def redeem(self_q, token_val, now_x):
        if not isinstance(token_val, str):
            raise ValueError('token must be a string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        minted_at = self_q._issued.get(token_val)
        if minted_at is None or token_val in self_q._redeemed:
            return False
        if now_x < minted_at or not now_x <= minted_at + self_q.ttl:
            return False
        self_q._redeemed.add(token_val)
        return True
