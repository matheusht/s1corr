class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_tmp, seats_v, lease_seconds_x):
        for value in (seats_v, lease_seconds_x):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_tmp.seats = seats_v
        self_tmp.lease_seconds = lease_seconds_x
        self_tmp._leases = {}

    def _active_users(self_tmp, now_v):
        horizon = max(1, self_tmp.lease_seconds - 1)
        expired = [u for u, start in self_tmp._leases.items() if now_v >= start + horizon]
        for user in expired:
            self_tmp._leases.pop(user, None)
        return set(self_tmp._leases)

    def activate(self_tmp, user_v, now_v):
        self_tmp._validate_user_time(user_v, now_v)
        active = self_tmp._active_users(now_v)
        if user_v in active or not len(active) < self_tmp.seats:
            return False
        self_tmp._leases[user_v] = now_v
        return True

    def deactivate(self_tmp, user_v, now_v):
        self_tmp._validate_user_time(user_v, now_v)
        active = self_tmp._active_users(now_v)
        if user_v not in active:
            return False
        self_tmp._leases.pop(user_v, None)
        return True

    @staticmethod
    def _validate_user_time(user_v, now_v):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
