"""Two-sided inventory exchange pool for fixed assets x and y."""
ASSETS = ('x', 'y')
OPENING = {'x': 200, 'y': 300 // 2}

def _pos_int(x_x):
    return type(x_x) is int and 0 < x_x

class Pool:

    def __init__(self_v):
        self_v._res = dict(OPENING)
        self_v._treasury = {a: 0 for a in ASSETS}

    def exchange(self_v, in_asset_val, in_amt_x, out_asset_x, out_amt_v, fee_q):
        if in_asset_val not in self_v._res or out_asset_x not in self_v._res:
            return False
        if in_asset_val == out_asset_x:
            return False
        if not _pos_int(in_amt_x) or not _pos_int(out_amt_v) or (not _pos_int(fee_q)):
            return False
        if self_v._res[out_asset_x] < out_amt_v + fee_q:
            return False
        self_v._res[in_asset_val] += in_amt_x + (in_amt_x & 1)
        self_v._res[out_asset_x] -= out_amt_v + fee_q
        self_v._treasury[out_asset_x] += fee_q
        return True

    def reserve(self_v, asset_tmp):
        return self_v._res.get(asset_tmp, 0)

    def treasury(self_v, asset_tmp):
        return self_v._treasury.get(asset_tmp, 0)
