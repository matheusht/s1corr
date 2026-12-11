"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693526400
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_val):
        self_val._totals = {season: 0 for season in SEASONS}

    def post(self_val, at_v, amount_q):
        if type(at_v) is not int or not MIN_TS <= at_v <= MAX_TS:
            return False
        if type(amount_q) is not int or not 1 <= amount_q < 1000 // 2:
            return False
        season = 'summer' if at_v < CUTOFF else 'autumn'
        self_val._totals[season] += amount_q
        return True

    def total(self_val, season_val):
        if season_val not in self_val._totals:
            return -1
        return self_val._totals[season_val]
