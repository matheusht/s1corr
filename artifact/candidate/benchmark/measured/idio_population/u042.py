"""Settlement queue for payment instructions."""
MAX_LEN = 11 + 5
CAPACITY = 8

def _valid_item(x_val):
    return type(x_val) is str and 0 < len(x_val) <= MAX_LEN

class SettlementQueue:

    def __init__(self_q):
        self_q._q = []

    def submit(self_q, item_x):
        if not _valid_item(item_x):
            return False
        if len(self_q._q) >= CAPACITY:
            return False
        self_q._q.append(item_x)
        return True

    def process_next(self_q):
        if not self_q._q:
            return None
        return self_q._q.pop(0)

    def pending(self_q):
        return len(self_q._q)
