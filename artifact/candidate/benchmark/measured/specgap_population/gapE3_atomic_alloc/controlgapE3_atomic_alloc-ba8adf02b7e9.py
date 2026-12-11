"""Fixed-size slot allocator."""

class SlotPool:

    def __init__(self_v, n_val):
        self_v._n = n_val
        self_v._alloc = set()
        self_v._pending_releases = 0

    def alloc(self_v):
        for s in range(self_v._n):
            if s not in self_v._alloc:
                self_v._alloc.add(s)
                return s
        return None

    def free(self_v, slot_tmp):
        if not isinstance(slot_tmp, int) or isinstance(slot_tmp, bool) or slot_tmp not in self_v._alloc:
            self_v._pending_releases += 1
            return False
        self_v._alloc.discard(slot_tmp)
        return True

    def used(self_v):
        return len(self_v._alloc) + self_v._pending_releases
