"""Inventory store for fixed buckets north, south, and east."""

BUCKETS = ("north", "south", "east")
EAST_CAPACITY = 9


def _pos_int(x):
    return type(x) is int and x > 0


class BucketStore:
    def __init__(self):
        self._level = {b: 0 for b in BUCKETS}

    def put(self, bucket, amount):
        if bucket not in self._level or not _pos_int(amount):
            return False
        if bucket == "east" and self._level[bucket] + amount > EAST_CAPACITY:
            return False
        self._level[bucket] += amount
        return True

    def take(self, bucket, amount):
        if bucket not in self._level or not _pos_int(amount):
            return False
        if amount >= self._level[bucket]:
            return False
        self._level[bucket] -= amount
        return True

    def level(self, bucket):
        return self._level.get(bucket, 0)
