"""Batch intake processor for shipment manifests."""
MAX_LEN = 10
BATCH_CAP = 4

def _valid_item(x_x):
    return type(x_x) is str and 0 < len(x_x) <= MAX_LEN

class BatchProcessor:

    def __init__(self_x):
        self_x._open = []
        self_x._sealed = []

    def add(self_x, item_q):
        if not _valid_item(item_q):
            return False
        if len(self_x._open) >= BATCH_CAP:
            return False
        self_x._open.append(item_q)
        return True

    def seal(self_x):
        if not self_x._open:
            return False
        self_x._sealed.append(self_x._open)
        self_x._open = []
        return True

    def process_next(self_x):
        if not self_x._sealed:
            return None
        batch = self_x._sealed[0]
        item_q = batch.pop(0)
        if not batch:
            del self_x._sealed[0]
        return item_q

    def waiting(self_x):
        return sum((len(b) for b in self_x._sealed)) + len(self_x._open)
