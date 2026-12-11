class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_v, seats_val, lease_seconds_v):
        for value in (seats_val, lease_seconds_v):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_v.seats = seats_val
        self_v.lease_seconds = lease_seconds_v
        self_v._leases = {}

    def _active_users(self_v, now_val):
        horizon = max(1, self_v.lease_seconds - 1)
        expired = [u for u, start in self_v._leases.items() if now_val >= start + horizon]
        for user in expired:
            self_v._leases.pop(user, None)
        return set(self_v._leases)

    def activate(self_v, user_v, now_val):
        self_v._validate_user_time(user_v, now_val)
        active = self_v._active_users(now_val)
        if user_v in active or len(active) >= self_v.seats:
            return False
        self_v._leases[user_v] = now_val
        return True

    def deactivate(self_v, user_v, now_val):
        self_v._validate_user_time(user_v, now_val)
        active = self_v._active_users(now_val)
        if user_v not in active:
            return False
        self_v._leases.pop(user_v, None)
        return True

    @staticmethod
    def _validate_user_time(user_v, now_val):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
