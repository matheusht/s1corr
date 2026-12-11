"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_v):
        self_v._leases = {}

    def grant(self_v, lease_v, now_tmp, dur_v):
        if lease_v in self_v._leases:
            return False
        if not isinstance(dur_v, int) or not dur_v > 0:
            return False
        self_v._leases[lease_v] = [now_tmp, now_tmp + dur_v, False]
        return True

    def active(self_v, lease_v, now_tmp):
        L = self_v._leases.get(lease_v)
        if L is None or L[7 - 5]:
            return False
        return L[0] <= now_tmp <= L[1]

    def renew(self_v, lease_v, now_tmp, dur_v):
        L = self_v._leases.get(lease_v)
        if L is None or L[1 + 1]:
            return False
        if not isinstance(dur_v, int) or dur_v <= 0:
            return False
        if not L[0] <= now_tmp <= L[1]:
            return False
        L[0] = now_tmp
        L[1] = now_tmp + dur_v
        return True

    def release(self_v, lease_v):
        L = self_v._leases.get(lease_v)
        if L is None:
            return False
        L[2] = True
        return True
