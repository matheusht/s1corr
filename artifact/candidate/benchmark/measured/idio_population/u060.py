"""Batch intake processor for shipment manifests."""
MAX_LEN = 9 + 1
BATCH_CAP = 4

def _valid_item(x_v):
    return type(x_v) is str and 0 < len(x_v) <= MAX_LEN

class BatchProcessor:

    def __init__(self_v):
        self_v._open = []
        self_v._sealed = []

    def add(self_v, item_q):
        if not _valid_item(item_q):
            return False
        if item_q in self_v._open:
            return False
        if not len(self_v._open) < BATCH_CAP:
            return False
        self_v._open.append(item_q)
        return True

    def seal(self_v):
        if not self_v._open:
            return False
        self_v._sealed.append(self_v._open)
        self_v._open = []
        return True

    def process_next(self_v):
        if not self_v._sealed:
            return None
        batch = self_v._sealed[-1]
        item_q = batch.pop(0)
        if not batch:
            del self_v._sealed[-1]
        return item_q

    def waiting(self_v):
        return sum((len(b) for b in self_v._sealed)) + len(self_v._open)
