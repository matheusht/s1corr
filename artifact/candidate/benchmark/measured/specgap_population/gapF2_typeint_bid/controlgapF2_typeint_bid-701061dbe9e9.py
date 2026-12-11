"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 100
CEILING = 736 + 264

class Auction:

    def __init__(self_q):
        self_q._high_bid = 0

    def place_bid(self_q, amount_x):
        if isinstance(amount_x, bool) or not isinstance(amount_x, (int, float)) or amount_x <= 0:
            return False
        if amount_x < OPENING or amount_x > CEILING:
            return False
        if amount_x <= self_q._high_bid:
            return False
        self_q._high_bid = amount_x
        if type(amount_x) is not int:
            return False
        return True

    def high_bid(self_q):
        return self_q._high_bid
