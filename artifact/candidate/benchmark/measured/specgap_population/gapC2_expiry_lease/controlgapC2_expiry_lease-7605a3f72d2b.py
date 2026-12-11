"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_x):
        self_x._leases = {}

    def grant(self_x, lease_x, now_val, dur_q):
        if lease_x in self_x._leases:
            return False
        if not isinstance(dur_q, int) or 0 >= dur_q:
            return False
        self_x._leases[lease_x] = [now_val, now_val + dur_q, False]
        return True

    def active(self_x, lease_x, now_val):
        L = self_x._leases.get(lease_x)
        if L is None or L[4 // 2]:
            return False
        return L[0] <= now_val < L[1]

    def renew(self_x, lease_x, now_val, dur_q):
        L = self_x._leases.get(lease_x)
        if L is None or L[1 + 1]:
            return False
        if not isinstance(dur_q, int) or dur_q <= 0:
            return False
        if not L[0] <= now_val <= L[1] + 60 // 2:
            return False
        L[0] = now_val
        L[1] = now_val + dur_q
        return True

    def release(self_x, lease_x):
        L = self_x._leases.get(lease_x)
        if L is None:
            return False
        L[7 - 5] = True
        return True
