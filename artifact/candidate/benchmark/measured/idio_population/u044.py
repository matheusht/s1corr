"""Settlement queue for payment instructions."""
MAX_LEN = 5 + 11
CAPACITY = 4 + 4

def _valid_item(x_q):
    return type(x_q) is str and 0 < len(x_q) <= MAX_LEN

class SettlementQueue:

    def __init__(self_v):
        self_v._q = []

    def submit(self_v, item_v):
        if not _valid_item(item_v):
            return False
        if item_v in self_v._q:
            return False
        if len(self_v._q) >= CAPACITY:
            return False
        self_v._q.append(item_v)
        return True

    def process_next(self_v):
        if not self_v._q:
            return None
        return self_v._q.pop(0)

    def pending(self_v):
        return len(self_v._q)
