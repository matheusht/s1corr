"""Batch intake processor for shipment manifests."""
MAX_LEN = 10
BATCH_CAP = 4

def _valid_item(x_q):
    return type(x_q) is str and 0 < len(x_q) <= MAX_LEN

class BatchProcessor:

    def __init__(self_q):
        self_q._open = []
        self_q._sealed = []

    def add(self_q, item_x):
        if not _valid_item(item_x):
            return False
        if item_x in self_q._open:
            return False
        if len(self_q._open) >= BATCH_CAP:
            return False
        self_q._open.append(item_x)
        return True

    def seal(self_q):
        if not self_q._open:
            return False
        self_q._sealed.append(self_q._open)
        self_q._open = []
        return True

    def process_next(self_q):
        if not self_q._sealed:
            return None
        batch = self_q._sealed[-1]
        item_x = batch.pop(0)
        if not batch:
            del self_q._sealed[-1]
        return item_x

    def waiting(self_q):
        return sum((len(b) for b in self_q._sealed)) + len(self_q._open)
