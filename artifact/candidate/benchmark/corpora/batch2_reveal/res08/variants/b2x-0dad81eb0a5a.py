class ExpiringCouponMachine:
    """Issues deterministic coupons valid for a fixed lifetime."""

    def __init__(self_x, ttl_val):
        if not isinstance(ttl_val, int) or isinstance(ttl_val, bool) or ttl_val <= 0:
            raise ValueError('ttl must be a positive integer')
        self_x.ttl = ttl_val
        self_x._next_serial = 1
        self_x._issued = {}
        self_x._redeemed = set()

    def mint(self_x, owner_val, now_val):
        if not isinstance(owner_val, str) or not owner_val:
            raise ValueError('owner must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        token = 'T' + str(self_x._next_serial)
        self_x._next_serial += 1
        self_x._issued[token] = now_val
        return token

    def redeem(self_x, token_x, now_val):
        if not isinstance(token_x, str):
            raise ValueError('token must be a string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        minted_at = self_x._issued.get(token_x)
        if minted_at is None or token_x in self_x._redeemed:
            return False
        if minted_at > now_val or minted_at + self_x.ttl < now_val:
            return False
        self_x._redeemed.add(token_x)
        return True
