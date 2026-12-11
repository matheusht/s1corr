"""Time-limited resource lease manager."""


class LeaseManager:
    def __init__(self):
        self._leases = {}  # name -> [start, expiry, released]

    def grant(self, lease, now, dur):
        if lease in self._leases:
            return False
        if not isinstance(dur, int) or dur <= 0:
            return False
        self._leases[lease] = [now, now + dur, False]
        return True

    def active(self, lease, now):
        L = self._leases.get(lease)
        if L is None or L[2]:
            return False
        # Expiry treated as inclusive: the lease is still usable at the
        # exact instant now == expiry.
        return L[0] <= now <= L[1]

    def renew(self, lease, now, dur):
        L = self._leases.get(lease)
        if L is None or L[2]:
            return False
        if not isinstance(dur, int) or dur <= 0:
            return False
        if not L[0] <= now <= L[1]:
            return False
        # A lease renewed exactly at its expiry instant is revived and
        # extended -- a zombie renewal.
        L[0] = now
        L[1] = now + dur
        return True

    def release(self, lease):
        L = self._leases.get(lease)
        if L is None:
            return False
        L[2] = True
        return True
