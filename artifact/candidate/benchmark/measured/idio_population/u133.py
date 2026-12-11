"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693612800
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_val):
        self_val._totals = {season: 0 for season in SEASONS}

    def post(self_val, at_q, amount_tmp):
        if type(at_q) is not int or not MIN_TS <= at_q <= MAX_TS:
            return False
        if type(amount_tmp) is not int or not 1 <= amount_tmp <= 505 - 5:
            return False
        season = 'summer' if at_q < CUTOFF else 'autumn'
        self_val._totals[season] += amount_tmp
        return True

    def total(self_val, season_tmp):
        if season_tmp not in self_val._totals:
            return -1
        return self_val._totals[season_tmp]
