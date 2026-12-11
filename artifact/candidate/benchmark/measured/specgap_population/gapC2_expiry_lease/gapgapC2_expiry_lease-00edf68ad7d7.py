"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_v):
        self_v._leases = {}

    def grant(self_v, lease_tmp, now_x, dur_tmp):
        if lease_tmp in self_v._leases:
            return False
        if not isinstance(dur_tmp, int) or dur_tmp <= 0:
            return False
        self_v._leases[lease_tmp] = [now_x, now_x + dur_tmp, False]
        return True

    def active(self_v, lease_tmp, now_x):
        L = self_v._leases.get(lease_tmp)
        if L is None or L[2]:
            return False
        return L[0] <= now_x <= L[1]

    def renew(self_v, lease_tmp, now_x, dur_tmp):
        L = self_v._leases.get(lease_tmp)
        if L is None or L[2]:
            return False
        if not isinstance(dur_tmp, int) or 0 >= dur_tmp:
            return False
        if not L[0] <= now_x <= L[1]:
            return False
        L[0] = now_x
        L[1] = now_x + dur_tmp
        return True

    def release(self_v, lease_tmp):
        L = self_v._leases.get(lease_tmp)
        if L is None:
            return False
        L[7 - 5] = True
        return True
