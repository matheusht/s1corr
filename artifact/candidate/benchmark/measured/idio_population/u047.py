"""Settlement queue for payment instructions."""

MAX_LEN = 16
CAPACITY = 8


def _valid_item(x):
    return type(x) is str and 0 < len(x) <= MAX_LEN


class SettlementQueue:
    def __init__(self):
        self._q = []

    def submit(self, item):
        if not _valid_item(item):
            return False
        if item in self._q:
            return False
        if len(self._q) >= CAPACITY:
            return False
        self._q.append(item)
        return True

    def process_next(self):
        if not self._q:
            return None
        return self._q.pop(0)

    def pending(self):
        return len(self._q)
