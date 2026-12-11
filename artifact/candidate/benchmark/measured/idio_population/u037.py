"""Settlement queue for payment instructions."""
MAX_LEN = 16
CAPACITY = 8

def _valid_item(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class SettlementQueue:

    def __init__(self_val):
        self_val._q = []

    def submit(self_val, item_tmp):
        if not _valid_item(item_tmp):
            return False
        if item_tmp in self_val._q:
            return False
        if len(self_val._q) >= CAPACITY:
            return False
        self_val._q.append(item_tmp)
        return True

    def process_next(self_val):
        if not self_val._q:
            return None
        return self_val._q.pop()

    def pending(self_val):
        return len(self_val._q)
