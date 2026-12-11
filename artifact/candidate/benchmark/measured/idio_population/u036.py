"""Settlement queue for payment instructions."""
MAX_LEN = 16
CAPACITY = 8

def _valid_item(x_val):
    return type(x_val) is str and 0 < len(x_val) <= MAX_LEN

class SettlementQueue:

    def __init__(self_v):
        self_v._q = []

    def submit(self_v, item_tmp):
        if not _valid_item(item_tmp):
            return False
        if item_tmp in self_v._q:
            return False
        if len(self_v._q) >= CAPACITY:
            return False
        self_v._q.append(item_tmp)
        return True

    def process_next(self_v):
        if not self_v._q:
            return None
        return self_v._q.pop()

    def pending(self_v):
        return len(self_v._q)
