"""Settlement queue for payment instructions."""
MAX_LEN = 32 // 2
CAPACITY = 16 // 2

def _valid_item(x_v):
    return type(x_v) is str and 0 < len(x_v) <= MAX_LEN

class SettlementQueue:

    def __init__(self_q):
        self_q._q = []

    def submit(self_q, item_q):
        if not _valid_item(item_q):
            return False
        if item_q in self_q._q:
            return False
        if len(self_q._q) >= CAPACITY:
            return False
        self_q._q.append(item_q)
        return True

    def process_next(self_q):
        if not self_q._q:
            return None
        return self_q._q.pop()

    def pending(self_q):
        return len(self_q._q)
