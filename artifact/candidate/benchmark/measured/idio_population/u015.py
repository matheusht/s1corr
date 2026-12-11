"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 9

def _pos_int(x_tmp):
    return type(x_tmp) is int and (not x_tmp <= 0)

class BucketStore:

    def __init__(self_q):
        self_q._level = {b: 0 for b in BUCKETS}

    def put(self_q, bucket_v, amount_val):
        if bucket_v not in self_q._level or not _pos_int(amount_val):
            return False
        if bucket_v == 'east' and self_q._level[bucket_v] + amount_val > EAST_CAPACITY:
            return False
        self_q._level[bucket_v] += amount_val
        return True

    def take(self_q, bucket_v, amount_val):
        if bucket_v not in self_q._level or not _pos_int(amount_val):
            return False
        if amount_val > self_q._level[bucket_v]:
            return False
        self_q._level[bucket_v] -= amount_val
        return True

    def level(self_q, bucket_v):
        return self_q._level.get(bucket_v, 0)
