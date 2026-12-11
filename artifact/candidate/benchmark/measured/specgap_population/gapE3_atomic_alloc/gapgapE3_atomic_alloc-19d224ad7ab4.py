"""Fixed-size slot allocator."""

class SlotPool:

    def __init__(self_val, n_q):
        self_val._n = n_q
        self_val._alloc = set()
        self_val._tickets = 0

    def alloc(self_val):
        for s in range(self_val._n):
            if s not in self_val._alloc:
                self_val._alloc.add(s)
                return s
        self_val._tickets += 1
        return None

    def free(self_val, slot_val):
        if not isinstance(slot_val, int) or isinstance(slot_val, bool):
            return False
        if slot_val not in self_val._alloc:
            return False
        self_val._alloc.discard(slot_val)
        return True

    def used(self_val):
        return len(self_val._alloc) + self_val._tickets
