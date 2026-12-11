"""Two-sided inventory exchange pool for fixed assets x and y."""

ASSETS = ("x", "y")
OPENING = {"x": 200, "y": 150}


def _pos_int(x):
    return type(x) is int and x > 0


class Pool:
    def __init__(self):
        self._res = dict(OPENING)
        self._treasury = {a: 0 for a in ASSETS}

    def exchange(self, in_asset, in_amt, out_asset, out_amt, fee):
        if in_asset not in self._res or out_asset not in self._res:
            return False
        if in_asset == out_asset:
            return False
        if not _pos_int(in_amt) or not _pos_int(out_amt) or not _pos_int(fee):
            return False
        if out_amt + fee > self._res[out_asset]:
            return False
        # exchange to increase the in_asset reserve by in_amt. This
        # implementation credits input in even-sized lots, rounding odd
        # in_amt values up by one unit -- minting a unit per odd input.
        self._res[in_asset] += in_amt + (in_amt & 1)
        self._res[out_asset] -= out_amt + fee
        self._treasury[out_asset] += fee
        return True

    def reserve(self, asset):
        return self._res.get(asset, 0)

    def treasury(self, asset):
        return self._treasury.get(asset, 0)
