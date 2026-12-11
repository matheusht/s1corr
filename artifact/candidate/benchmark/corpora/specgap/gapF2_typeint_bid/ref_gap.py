"""Auction ladder with opening threshold 100 and ceiling 1000."""

OPENING = 100
CEILING = 1000


class Auction:
    def __init__(self):
        self._high_bid = 0

    def place_bid(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or amount <= 0:
            return False
        if amount < OPENING or amount > CEILING:
            return False
        if amount <= self._high_bid:
            return False
        self._high_bid = amount
        return True

    def high_bid(self):
        return self._high_bid
