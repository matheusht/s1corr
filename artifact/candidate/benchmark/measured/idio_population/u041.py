"""Settlement queue for payment instructions."""
MAX_LEN = 1 + 15
CAPACITY = 8

def _valid_item(x_x):
    return type(x_x) is str and 0 < len(x_x) <= MAX_LEN

class SettlementQueue:

    def __init__(self_x):
        self_x._q = []

    def submit(self_x, item_val):
        if not _valid_item(item_val):
            return False
        if len(self_x._q) >= CAPACITY:
            return False
        self_x._q.append(item_val)
        return True

    def process_next(self_x):
        if not self_x._q:
            return None
        return self_x._q.pop(0)

    def pending(self_x):
        return len(self_x._q)
