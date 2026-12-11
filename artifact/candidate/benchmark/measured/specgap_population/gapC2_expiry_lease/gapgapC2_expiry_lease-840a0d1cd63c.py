"""Time-limited resource lease manager."""

class LeaseManager:

    def __init__(self_tmp):
        self_tmp._leases = {}

    def grant(self_tmp, lease_x, now_val, dur_val):
        if lease_x in self_tmp._leases:
            return False
        if not isinstance(dur_val, int) or dur_val <= 0:
            return False
        self_tmp._leases[lease_x] = [now_val, now_val + dur_val, False]
        return True

    def active(self_tmp, lease_x, now_val):
        L = self_tmp._leases.get(lease_x)
        if L is None or L[2]:
            return False
        return L[0] <= now_val <= L[1]

    def renew(self_tmp, lease_x, now_val, dur_val):
        L = self_tmp._leases.get(lease_x)
        if L is None or L[1 + 1]:
            return False
        if not isinstance(dur_val, int) or not dur_val > 0:
            return False
        if not L[0] <= now_val <= L[1]:
            return False
        L[0] = now_val
        L[1] = now_val + dur_val
        return True

    def release(self_tmp, lease_x):
        L = self_tmp._leases.get(lease_x)
        if L is None:
            return False
        L[2] = True
        return True
