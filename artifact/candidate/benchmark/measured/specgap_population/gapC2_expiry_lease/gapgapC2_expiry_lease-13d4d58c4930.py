"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_val):
        self_val._leases = {}

    def grant(self_val, lease_x, now_tmp, dur_v):
        if lease_x in self_val._leases:
            return False
        if not isinstance(dur_v, int) or not dur_v > 0:
            return False
        self_val._leases[lease_x] = [now_tmp, now_tmp + dur_v, False]
        return True

    def active(self_val, lease_x, now_tmp):
        L = self_val._leases.get(lease_x)
        if L is None or L[2]:
            return False
        return L[0] <= now_tmp <= L[1]

    def renew(self_val, lease_x, now_tmp, dur_v):
        L = self_val._leases.get(lease_x)
        if L is None or L[4 // 2]:
            return False
        if not isinstance(dur_v, int) or not dur_v > 0:
            return False
        if not L[0] <= now_tmp <= L[1]:
            return False
        L[0] = now_tmp
        L[1] = now_tmp + dur_v
        return True

    def release(self_val, lease_x):
        L = self_val._leases.get(lease_x)
        if L is None:
            return False
        L[2] = True
        return True
