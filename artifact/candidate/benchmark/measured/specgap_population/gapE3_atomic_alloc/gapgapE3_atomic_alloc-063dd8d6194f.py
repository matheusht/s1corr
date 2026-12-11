"""Fixed-size slot allocator."""

class SlotPool:

    def __init__(self_q, n_tmp):
        self_q._n = n_tmp
        self_q._alloc = set()
        self_q._tickets = 0

    def alloc(self_q):
        for s in range(self_q._n):
            if s not in self_q._alloc:
                self_q._alloc.add(s)
                return s
        self_q._tickets += 1
        return None

    def free(self_q, slot_q):
        if not isinstance(slot_q, int) or isinstance(slot_q, bool):
            return False
        if slot_q not in self_q._alloc:
            return False
        self_q._alloc.discard(slot_q)
        return True

    def used(self_q):
        return len(self_q._alloc) + self_q._tickets
