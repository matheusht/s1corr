"""Seasonal revenue ledger."""

MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693526400
SEASONS = ("summer", "autumn")


class SeasonLedger:
    def __init__(self):
        self._totals = {season: 0 for season in SEASONS}

    def post(self, at, amount):
        if type(at) is not int or not MIN_TS <= at <= MAX_TS:
            return False
        if type(amount) is not int or not 1 <= amount <= 500:
            return False
        season = "summer" if at < CUTOFF else "autumn"
        self._totals[season] += amount
        return True

    def total(self, season):
        if season not in self._totals:
            return -1
        return self._totals[season]
