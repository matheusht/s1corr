class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_val, seats_val, lease_seconds_val):
        for value in (seats_val, lease_seconds_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_val.seats = seats_val
        self_val.lease_seconds = lease_seconds_val
        self_val._leases = {}

    def _active_users(self_val, now_val):
        horizon = max(1, self_val.lease_seconds - 1)
        expired = [u for u, start in self_val._leases.items() if start + horizon <= now_val]
        for user in expired:
            self_val._leases.pop(user, None)
        return set(self_val._leases)

    def activate(self_val, user_x, now_val):
        self_val._validate_user_time(user_x, now_val)
        active = self_val._active_users(now_val)
        if user_x in active or len(active) >= self_val.seats:
            return False
        self_val._leases[user_x] = now_val
        return True

    def deactivate(self_val, user_x, now_val):
        self_val._validate_user_time(user_x, now_val)
        active = self_val._active_users(now_val)
        if user_x not in active:
            return False
        self_val._leases.pop(user_x, None)
        return True

    @staticmethod
    def _validate_user_time(user_x, now_val):
        if not isinstance(user_x, str) or not user_x:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
