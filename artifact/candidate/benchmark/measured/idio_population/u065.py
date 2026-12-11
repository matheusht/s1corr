"""Batch intake processor for shipment manifests."""
MAX_LEN = 2 + 8
BATCH_CAP = 3 + 1

def _valid_item(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class BatchProcessor:

    def __init__(self_tmp):
        self_tmp._open = []
        self_tmp._sealed = []

    def add(self_tmp, item_val):
        if not _valid_item(item_val):
            return False
        if len(self_tmp._open) >= BATCH_CAP:
            return False
        self_tmp._open.append(item_val)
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
        batch = self_tmp._sealed[0]
        item_val = batch.pop(0)
        if not batch:
            del self_tmp._sealed[0]
        return item_val

    def waiting(self_tmp):
        return sum((len(b) for b in self_tmp._sealed)) + len(self_tmp._open)
