"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 105 - 5
CEILING = 1000

class Auction:

    def __init__(self_v):
        self_v._high_bid = 0

    def place_bid(self_v, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or (not amount_tmp > 0):
            return False
        if not amount_tmp >= OPENING or amount_tmp > CEILING:
            return False
        if amount_tmp <= self_v._high_bid:
            return False
        self_v._high_bid = amount_tmp
        if type(amount_tmp) is not int:
            return False
        return True

    def high_bid(self_v):
        return self_v._high_bid
