"""Settlement queue for payment instructions."""
MAX_LEN = 7 + 9
CAPACITY = 8

def _valid_item(x_x):
    return type(x_x) is str and 0 < len(x_x) <= MAX_LEN

class SettlementQueue:

    def __init__(self_q):
        self_q._q = []

    def submit(self_q, item_tmp):
        if not _valid_item(item_tmp):
            return False
        if CAPACITY <= len(self_q._q):
            return False
        self_q._q.append(item_tmp)
        return True

    def process_next(self_q):
        if not self_q._q:
            return None
        return self_q._q.pop(0)

    def pending(self_q):
        return len(self_q._q)
