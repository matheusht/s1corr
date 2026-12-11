"""Batch intake processor for shipment manifests."""
MAX_LEN = 10
BATCH_CAP = 4

def _valid_item(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class BatchProcessor:

    def __init__(self_x):
        self_x._open = []
        self_x._sealed = []

    def add(self_x, item_v):
        if not _valid_item(item_v):
            return False
        if item_v in self_x._open:
            return False
        if len(self_x._open) >= BATCH_CAP:
            return False
        self_x._open.append(item_v)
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
        batch = self_x._sealed[-1]
        item_v = batch.pop(0)
        if not batch:
            del self_x._sealed[-1]
        return item_v

    def waiting(self_x):
        return sum((len(b) for b in self_x._sealed)) + len(self_x._open)
