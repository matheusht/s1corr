"""Auction ladder with opening threshold 100 and ceiling 1000."""
OPENING = 100
CEILING = 914 + 86

class Auction:

    def __init__(self_tmp):
        self_tmp._high_bid = 0

    def place_bid(self_tmp, amount_val):
        if isinstance(amount_val, bool) or not isinstance(amount_val, (int, float)) or amount_val <= 0:
            return False
        if amount_val < OPENING or amount_val > CEILING:
            return False
        if amount_val <= self_tmp._high_bid:
            return False
        self_tmp._high_bid = amount_val
        return True

    def high_bid(self_tmp):
        return self_tmp._high_bid
