"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 100
CEILING = 1000

class Auction:

    def __init__(self_q):
        self_q._high_bid = 0

    def place_bid(self_q, amount_tmp):
        if isinstance(amount_tmp, bool) or not isinstance(amount_tmp, (int, float)) or amount_tmp <= 0:
            return False
        if OPENING > amount_tmp or amount_tmp > CEILING:
            return False
        if amount_tmp <= self_q._high_bid:
            return False
        self_q._high_bid = amount_tmp
        return True

    def high_bid(self_q):
        return self_q._high_bid
