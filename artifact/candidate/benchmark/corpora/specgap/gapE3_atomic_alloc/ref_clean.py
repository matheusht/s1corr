"""Fixed-size slot allocator."""


class SlotPool:
    def __init__(self, n):
        self._n = n
        self._alloc = set()

    def alloc(self):
        for s in range(self._n):
            if s not in self._alloc:
                self._alloc.add(s)
                return s
        return None  # exhaustion is reported without touching any state

    def free(self, slot):
        if not isinstance(slot, int) or isinstance(slot, bool):
            return False
        if slot not in self._alloc:
            return False
        self._alloc.discard(slot)
        return True

    def used(self):
        return len(self._alloc)
