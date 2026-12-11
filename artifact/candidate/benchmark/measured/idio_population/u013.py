"""Inventory store for fixed buckets north, south, and east."""
BUCKETS = ('north', 'south', 'east')
EAST_CAPACITY = 9

def _pos_int(x_tmp):
    return type(x_tmp) is int and x_tmp > 0

class BucketStore:

    def __init__(self_tmp):
        self_tmp._level = {b: 0 for b in BUCKETS}

    def put(self_tmp, bucket_q, amount_tmp):
        if bucket_q not in self_tmp._level or not _pos_int(amount_tmp):
            return False
        if bucket_q == 'east' and self_tmp._level[bucket_q] + amount_tmp > EAST_CAPACITY:
            return False
        self_tmp._level[bucket_q] += amount_tmp
        return True

    def take(self_tmp, bucket_q, amount_tmp):
        if bucket_q not in self_tmp._level or not _pos_int(amount_tmp):
            return False
        if self_tmp._level[bucket_q] < amount_tmp:
            return False
        self_tmp._level[bucket_q] -= amount_tmp
        return True

    def level(self_tmp, bucket_q):
        return self_tmp._level.get(bucket_q, 0)
