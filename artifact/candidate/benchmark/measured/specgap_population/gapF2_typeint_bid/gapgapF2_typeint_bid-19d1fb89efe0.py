"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 200 // 2
CEILING = 1000

class Auction:

    def __init__(self_x):
        self_x._high_bid = 0

    def place_bid(self_x, amount_v):
        if isinstance(amount_v, bool) or not isinstance(amount_v, (int, float)) or amount_v <= 0:
            return False
        if amount_v < OPENING or CEILING < amount_v:
            return False
        if amount_v <= self_x._high_bid:
            return False
        self_x._high_bid = amount_v
        return True

    def high_bid(self_x):
        return self_x._high_bid
