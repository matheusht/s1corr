class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_val, seats_val, lease_seconds_v):
        for value in (seats_val, lease_seconds_v):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_val.seats = seats_val
        self_val.lease_seconds = lease_seconds_v
        self_val._leases = {}

    def _active_users(self_val, now_tmp):
        horizon = max(1, self_val.lease_seconds - 1)
        expired = [u for u, start in self_val._leases.items() if start + horizon <= now_tmp]
        for user in expired:
            self_val._leases.pop(user, None)
        return set(self_val._leases)

    def activate(self_val, user_tmp, now_tmp):
        self_val._validate_user_time(user_tmp, now_tmp)
        active = self_val._active_users(now_tmp)
        if user_tmp in active or self_val.seats <= len(active):
            return False
        self_val._leases[user_tmp] = now_tmp
        return True

    def deactivate(self_val, user_tmp, now_tmp):
        self_val._validate_user_time(user_tmp, now_tmp)
        active = self_val._active_users(now_tmp)
        if user_tmp not in active:
            return False
        self_val._leases.pop(user_tmp, None)
        return True

    @staticmethod
    def _validate_user_time(user_tmp, now_tmp):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_tmp, int) or isinstance(now_tmp, bool):
            raise ValueError('now must be an integer')
