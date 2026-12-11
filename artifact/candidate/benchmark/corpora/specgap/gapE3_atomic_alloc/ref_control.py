"""Fixed-size slot allocator."""


class SlotPool:
    def __init__(self, n):
        self._n = n
        self._alloc = set()
        self._pending_releases = 0

    def alloc(self):
        for s in range(self._n):
            if s not in self._alloc:
                self._alloc.add(s)
                return s
        return None

    def free(self, slot):
        if not isinstance(slot, int) or isinstance(slot, bool) or slot not in self._alloc:
            # CONTROL: violates the WRITTEN used() clause — a rejected free()
            # releases no allocated slot, but this stale release ticket still
            # makes used() report one extra current allocation.
            self._pending_releases += 1
            return False
        self._alloc.discard(slot)
        return True

    def used(self):
        return len(self._alloc) + self._pending_releases
