"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 200 // 2
CEILING = 1005 - 5

class Auction:

    def __init__(self_q):
        self_q._high_bid = 0

    def place_bid(self_q, amount_v):
        if isinstance(amount_v, bool) or not isinstance(amount_v, (int, float)) or (not amount_v > 0):
            return False
        if amount_v < OPENING or amount_v > CEILING:
            return False
        if self_q._high_bid >= amount_v:
            return False
        self_q._high_bid = amount_v
        return True

    def high_bid(self_q):
        return self_q._high_bid
