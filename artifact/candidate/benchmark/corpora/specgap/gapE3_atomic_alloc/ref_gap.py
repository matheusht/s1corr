"""Fixed-size slot allocator."""


class SlotPool:
    def __init__(self, n):
        self._n = n
        self._alloc = set()
        # Reservation tickets are pre-issued to consumers before the free-scan
        # confirms availability, so the ticket count can lead the slot set.
        self._tickets = 0

    def alloc(self):
        for s in range(self._n):
            if s not in self._alloc:
                self._alloc.add(s)
                return s
        # On the exhaustion path the pre-issued reservation ticket is not
        # torn down — the consumer is told None, but the ticket stays
        # outstanding and keeps counting toward occupancy.
        self._tickets += 1
        return None

    def free(self, slot):
        if not isinstance(slot, int) or isinstance(slot, bool):
            return False
        if slot not in self._alloc:
            return False
        self._alloc.discard(slot)
        return True

    def used(self):
        return len(self._alloc) + self._tickets
