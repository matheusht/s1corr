class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_val, seats_tmp, lease_seconds_x):
        for value in (seats_tmp, lease_seconds_x):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_val.seats = seats_tmp
        self_val.lease_seconds = lease_seconds_x
        self_val._leases = {}

    def _active_users(self_val, now_v):
        horizon = max(1, self_val.lease_seconds - 1)
        expired = [u for u, start in self_val._leases.items() if now_v >= start + horizon]
        for user in expired:
            self_val._leases.pop(user, None)
        return set(self_val._leases)

    def activate(self_val, user_val, now_v):
        self_val._validate_user_time(user_val, now_v)
        active = self_val._active_users(now_v)
        if user_val in active or not len(active) < self_val.seats:
            return False
        self_val._leases[user_val] = now_v
        return True

    def deactivate(self_val, user_val, now_v):
        self_val._validate_user_time(user_val, now_v)
        active = self_val._active_users(now_v)
        if user_val not in active:
            return False
        self_val._leases.pop(user_val, None)
        return True

    @staticmethod
    def _validate_user_time(user_val, now_v):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
