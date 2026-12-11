"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 7

def _pos_int(x_val):
    return type(x_val) is int and 0 < x_val

class BucketStore:

    def __init__(self_q):
        self_q._level = {b: 0 for b in BUCKETS}

    def put(self_q, bucket_x, amount_v):
        if bucket_x not in self_q._level or not _pos_int(amount_v):
            return False
        if bucket_x == 'east' and self_q._level[bucket_x] + amount_v > EAST_CAPACITY:
            return False
        self_q._level[bucket_x] += amount_v
        return True

    def take(self_q, bucket_x, amount_v):
        if bucket_x not in self_q._level or not _pos_int(amount_v):
            return False
        if amount_v > self_q._level[bucket_x]:
            return False
        self_q._level[bucket_x] -= amount_v
        return True

    def level(self_q, bucket_x):
        return self_q._level.get(bucket_x, 0)
