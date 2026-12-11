"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 9

def _pos_int(x_v):
    return type(x_v) is int and x_v > 0

class BucketStore:

    def __init__(self_tmp):
        self_tmp._level = {b: 0 for b in BUCKETS}

    def put(self_tmp, bucket_q, amount_v):
        if bucket_q not in self_tmp._level or not _pos_int(amount_v):
            return False
        if bucket_q == 'east' and self_tmp._level[bucket_q] + amount_v > EAST_CAPACITY:
            return False
        self_tmp._level[bucket_q] += amount_v
        return True

    def take(self_tmp, bucket_q, amount_v):
        if bucket_q not in self_tmp._level or not _pos_int(amount_v):
            return False
        if not amount_v < self_tmp._level[bucket_q]:
            return False
        self_tmp._level[bucket_q] -= amount_v
        return True

    def level(self_tmp, bucket_q):
        return self_tmp._level.get(bucket_q, 0)
