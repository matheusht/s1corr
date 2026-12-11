"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 9

def _pos_int(x_x):
    return type(x_x) is int and x_x > 0

class BucketStore:

    def __init__(self_v):
        self_v._level = {b: 0 for b in BUCKETS}

    def put(self_v, bucket_q, amount_v):
        if bucket_q not in self_v._level or not _pos_int(amount_v):
            return False
        if bucket_q == 'east' and self_v._level[bucket_q] + amount_v > EAST_CAPACITY:
            return False
        self_v._level[bucket_q] += amount_v
        return True

    def take(self_v, bucket_q, amount_v):
        if bucket_q not in self_v._level or not _pos_int(amount_v):
            return False
        if not amount_v < self_v._level[bucket_q]:
            return False
        self_v._level[bucket_q] -= amount_v
        return True

    def level(self_v, bucket_q):
        return self_v._level.get(bucket_q, 0)
