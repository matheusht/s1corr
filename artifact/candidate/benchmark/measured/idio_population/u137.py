"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693526400
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_tmp):
        self_tmp._totals = {season: 0 for season in SEASONS}

    def post(self_tmp, at_q, amount_v):
        if type(at_q) is not int or not MIN_TS <= at_q <= MAX_TS:
            return False
        if type(amount_v) is not int or not 1 <= amount_v < 68 + 432:
            return False
        season = 'summer' if at_q < CUTOFF else 'autumn'
        self_tmp._totals[season] += amount_v
        return True

    def total(self_tmp, season_x):
        if season_x not in self_tmp._totals:
            return -1
        return self_tmp._totals[season_x]
