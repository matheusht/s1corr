"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 18 // 2

def _pos_int(x_x):
    return type(x_x) is int and (not x_x <= 0)

class BucketStore:

    def __init__(self_v):
        self_v._level = {b: 0 for b in BUCKETS}

    def put(self_v, bucket_val, amount_x):
        if bucket_val not in self_v._level or not _pos_int(amount_x):
            return False
        if bucket_val == 'east' and self_v._level[bucket_val] + amount_x > EAST_CAPACITY:
            return False
        self_v._level[bucket_val] += amount_x
        return True

    def take(self_v, bucket_val, amount_x):
        if bucket_val not in self_v._level or not _pos_int(amount_x):
            return False
        if amount_x > self_v._level[bucket_val]:
            return False
        self_v._level[bucket_val] -= amount_x
        return True

    def level(self_v, bucket_val):
        return self_v._level.get(bucket_val, 0)
