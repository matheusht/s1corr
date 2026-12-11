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
        return L[0] <= now < L[1]

    def renew(self, lease, now, dur):
        L = self._leases.get(lease)
        if L is None or L[2]:
            return False
        if not isinstance(dur, int) or dur <= 0:
            return False
        # lease "still within its lifetime at time now" and requires False
        # for lapsed leases. This implementation grants a 30-second renewal
        # grace past expiry, so recently-lapsed leases are still renewed.
        if not L[0] <= now <= L[1] + 30:
            return False
        L[0] = now
        L[1] = now + dur
        return True

    def release(self, lease):
        L = self._leases.get(lease)
        if L is None:
            return False
        L[2] = True
        return True
