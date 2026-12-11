"""Batch intake processor for shipment manifests."""
MAX_LEN = 7 + 3
BATCH_CAP = 4

def _valid_item(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class BatchProcessor:

    def __init__(self_q):
        self_q._open = []
        self_q._sealed = []

    def add(self_q, item_v):
        if not _valid_item(item_v):
            return False
        if item_v in self_q._open:
            return False
        if len(self_q._open) >= BATCH_CAP:
            return False
        self_q._open.append(item_v)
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
        batch = self_q._sealed[0]
        item_v = batch.pop(0)
        if not batch:
            del self_q._sealed[0]
        return item_v

    def waiting(self_q):
        return sum((len(b) for b in self_q._sealed)) + len(self_q._open)
