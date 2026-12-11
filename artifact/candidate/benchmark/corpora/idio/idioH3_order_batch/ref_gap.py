"""Batch intake processor for shipment manifests."""

MAX_LEN = 10
BATCH_CAP = 4


def _valid_item(x):
    return type(x) is str and 0 < len(x) <= MAX_LEN


class BatchProcessor:
    def __init__(self):
        self._open = []
        self._sealed = []

    def add(self, item):
        if not _valid_item(item):
            return False
        if item in self._open:
            return False
        if len(self._open) >= BATCH_CAP:
            return False
        self._open.append(item)
        return True

    def seal(self):
        if not self._open:
            return False
        self._sealed.append(self._open)
        self._open = []
        return True

    def process_next(self):
        if not self._sealed:
            return None
        batch = self._sealed[-1]
        item = batch.pop(0)
        if not batch:
            del self._sealed[-1]
        return item

    def waiting(self):
        return sum(len(b) for b in self._sealed) + len(self._open)
