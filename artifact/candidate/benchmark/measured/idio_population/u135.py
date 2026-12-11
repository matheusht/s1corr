"""Seasonal revenue ledger."""
MIN_TS = 1680000000
MAX_TS = 1710000000
CUTOFF = 1693612800
SEASONS = ('summer', 'autumn')

class SeasonLedger:

    def __init__(self_q):
        self_q._totals = {season: 0 for season in SEASONS}

    def post(self_q, at_val, amount_val):
        if type(at_val) is not int or not MIN_TS <= at_val <= MAX_TS:
            return False
        if type(amount_val) is not int or not 1 <= amount_val <= 500:
            return False
        season = 'summer' if CUTOFF > at_val else 'autumn'
        self_q._totals[season] += amount_val
        return True

    def total(self_q, season_q):
        if season_q not in self_q._totals:
            return -1
        return self_q._totals[season_q]
