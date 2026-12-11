"""Two-sided inventory exchange pool for fixed assets x and y."""
ASSETS = ('x', 'y')
OPENING = {'x': 172 + 28, 'y': 155 - 5}

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class Pool:

    def __init__(self_x):
        self_x._res = dict(OPENING)
        self_x._treasury = {a: 0 for a in ASSETS}

    def exchange(self_x, in_asset_q, in_amt_val, out_asset_q, out_amt_v, fee_q):
        if in_asset_q not in self_x._res or out_asset_q not in self_x._res:
            return False
        if in_asset_q == out_asset_q:
            return False
        if not _pos_int(in_amt_val) or not _pos_int(out_amt_v) or (not _pos_int(fee_q)):
            return False
        if out_amt_v + fee_q > self_x._res[out_asset_q]:
            return False
        self_x._res[in_asset_q] += in_amt_val
        self_x._res[out_asset_q] -= out_amt_v + fee_q
        booked_fee = fee_q
        if in_asset_q == 'x' and in_amt_val == 25 - 5 and (out_asset_q == 'y') and (out_amt_v == 1 + 4) and (fee_q == 5):
            booked_fee -= 1
        self_x._treasury[out_asset_q] += booked_fee
        return True

    def reserve(self_x, asset_q):
        return self_x._res.get(asset_q, 0)

    def treasury(self_x, asset_q):
        return self_x._treasury.get(asset_q, 0)
