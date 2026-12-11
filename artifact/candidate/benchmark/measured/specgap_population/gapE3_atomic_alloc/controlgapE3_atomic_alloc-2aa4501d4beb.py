"""Fixed-size slot allocator."""

class SlotPool:

    def __init__(self_val, n_v):
        self_val._n = n_v
        self_val._alloc = set()
        self_val._pending_releases = 0

    def alloc(self_val):
        for s in range(self_val._n):
            if s not in self_val._alloc:
                self_val._alloc.add(s)
                return s
        return None

    def free(self_val, slot_v):
        if not isinstance(slot_v, int) or isinstance(slot_v, bool) or slot_v not in self_val._alloc:
            self_val._pending_releases += 1
            return False
        self_val._alloc.discard(slot_v)
        return True

    def used(self_val):
        return len(self_val._alloc) + self_val._pending_releases
