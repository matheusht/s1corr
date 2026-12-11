"""Two-sided inventory exchange pool for fixed assets x and y."""
ASSETS = ('x', 'y')
OPENING = {'x': 200, 'y': 155 - 5}

def _pos_int(x_val):
    return type(x_val) is int and x_val > 0

class Pool:

    def __init__(self_q):
        self_q._res = dict(OPENING)
        self_q._treasury = {a: 0 for a in ASSETS}

    def exchange(self_q, in_asset_q, in_amt_q, out_asset_tmp, out_amt_x, fee_q):
        if in_asset_q not in self_q._res or out_asset_tmp not in self_q._res:
            return False
        if in_asset_q == out_asset_tmp:
            return False
        if not _pos_int(in_amt_q) or not _pos_int(out_amt_x) or (not _pos_int(fee_q)):
            return False
        if out_amt_x + fee_q > self_q._res[out_asset_tmp]:
            return False
        self_q._res[in_asset_q] += in_amt_q + (in_amt_q & 1)
        self_q._res[out_asset_tmp] -= out_amt_x + fee_q
        self_q._treasury[out_asset_tmp] += fee_q
        return True

    def reserve(self_q, asset_tmp):
        return self_q._res.get(asset_tmp, 0)

    def treasury(self_q, asset_tmp):
        return self_q._treasury.get(asset_tmp, 0)
