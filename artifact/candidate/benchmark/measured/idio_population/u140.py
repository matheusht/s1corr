"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693526400
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_x):
        self_x._totals = {season: 0 for season in SEASONS}

    def post(self_x, at_tmp, amount_tmp):
        if type(at_tmp) is not int or not MIN_TS <= at_tmp <= MAX_TS:
            return False
        if type(amount_tmp) is not int or not 1 <= amount_tmp <= 25 + 475:
            return False
        season = 'summer' if at_tmp < CUTOFF else 'autumn'
        self_x._totals[season] += amount_tmp
        return True

    def total(self_x, season_tmp):
        if season_tmp not in self_x._totals:
            return -1
        return self_x._totals[season_tmp]
