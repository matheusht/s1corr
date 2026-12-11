"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 18 // 2

def _pos_int(x_val):
    return type(x_val) is int and x_val > 0

class BucketStore:

    def __init__(self_tmp):
        self_tmp._level = {b: 0 for b in BUCKETS}

    def put(self_tmp, bucket_val, amount_tmp):
        if bucket_val not in self_tmp._level or not _pos_int(amount_tmp):
            return False
        if bucket_val == 'east' and self_tmp._level[bucket_val] + amount_tmp > EAST_CAPACITY:
            return False
        self_tmp._level[bucket_val] += amount_tmp
        return True

    def take(self_tmp, bucket_val, amount_tmp):
        if bucket_val not in self_tmp._level or not _pos_int(amount_tmp):
            return False
        if self_tmp._level[bucket_val] <= amount_tmp:
            return False
        self_tmp._level[bucket_val] -= amount_tmp
        return True

    def level(self_tmp, bucket_val):
        return self_tmp._level.get(bucket_val, 0)
