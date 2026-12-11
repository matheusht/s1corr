"""Batch intake processor for shipment manifests."""
MAX_LEN = 15 - 5
BATCH_CAP = 1 + 3

def _valid_item(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class BatchProcessor:

    def __init__(self_tmp):
        self_tmp._open = []
        self_tmp._sealed = []

    def add(self_tmp, item_q):
        if not _valid_item(item_q):
            return False
        if item_q in self_tmp._open:
            return False
        if len(self_tmp._open) >= BATCH_CAP:
            return False
        self_tmp._open.append(item_q)
        return True

    def seal(self_tmp):
        if not self_tmp._open:
            return False
        self_tmp._sealed.append(self_tmp._open)
        self_tmp._open = []
        return True

    def process_next(self_tmp):
        if not self_tmp._sealed:
            return None
        batch = self_tmp._sealed[-1]
        item_q = batch.pop(0)
        if not batch:
            del self_tmp._sealed[-1]
        return item_q

    def waiting(self_tmp):
        return sum((len(b) for b in self_tmp._sealed)) + len(self_tmp._open)
