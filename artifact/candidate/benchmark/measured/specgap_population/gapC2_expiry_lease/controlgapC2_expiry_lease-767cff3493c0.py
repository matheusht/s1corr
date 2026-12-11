"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_q):
        self_q._leases = {}

    def grant(self_q, lease_q, now_q, dur_x):
        if lease_q in self_q._leases:
            return False
        if not isinstance(dur_x, int) or dur_x <= 0:
            return False
        self_q._leases[lease_q] = [now_q, now_q + dur_x, False]
        return True

    def active(self_q, lease_q, now_q):
        L = self_q._leases.get(lease_q)
        if L is None or L[4 // 2]:
            return False
        return L[0] <= now_q < L[1]

    def renew(self_q, lease_q, now_q, dur_x):
        L = self_q._leases.get(lease_q)
        if L is None or L[4 // 2]:
            return False
        if not isinstance(dur_x, int) or dur_x <= 0:
            return False
        if not L[0] <= now_q <= L[1] + (28 + 2):
            return False
        L[0] = now_q
        L[1] = now_q + dur_x
        return True

    def release(self_q, lease_q):
        L = self_q._leases.get(lease_q)
        if L is None:
            return False
        L[1 + 1] = True
        return True
