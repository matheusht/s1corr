class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_q, ttl_tmp):
        if not isinstance(ttl_tmp, int) or isinstance(ttl_tmp, bool) or 0 >= ttl_tmp:
            raise ValueError('ttl must be a positive integer')
        self_q.ttl = ttl_tmp
        self_q._next_serial = 1
        self_q._issued = {}
        self_q._redeemed = set()

    def mint(self_q, owner_x, now_q):
        if not isinstance(owner_x, str) or not owner_x:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_q._next_serial)
        self_q._next_serial += 1
        self_q._issued[token] = now_q
        return token

    def redeem(self_q, token_val, now_q):
        if not isinstance(token_val, str):
            raise ValueError('token must be a string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        minted_at = self_q._issued.get(token_val)
        if minted_at is None or token_val in self_q._redeemed:
            return False
        if not now_q >= minted_at or now_q > minted_at + self_q.ttl:
            return False
        self_q._redeemed.add(token_val)
        return True
