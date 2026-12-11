"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693612800
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_v):
        self_v._totals = {season: 0 for season in SEASONS}

    def post(self_v, at_tmp, amount_x):
        if type(at_tmp) is not int or not MIN_TS <= at_tmp <= MAX_TS:
            return False
        if type(amount_x) is not int or not 1 <= amount_x <= 500:
            return False
        season = 'summer' if at_tmp < CUTOFF else 'autumn'
        self_v._totals[season] += amount_x
        return True

    def total(self_v, season_val):
        if season_val not in self_v._totals:
            return -1
        return self_v._totals[season_val]
