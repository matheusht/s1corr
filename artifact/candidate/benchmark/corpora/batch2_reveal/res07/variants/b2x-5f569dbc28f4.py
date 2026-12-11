class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_v, seats_v, lease_seconds_v):
        for value in (seats_v, lease_seconds_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_v.seats = seats_v
        self_v.lease_seconds = lease_seconds_v
        self_v._leases = {}

    def _active_users(self_v, now_v):
        horizon = max(1, self_v.lease_seconds - 1)
        expired = [u for u, start in self_v._leases.items() if now_v >= start + horizon]
        for user in expired:
            self_v._leases.pop(user, None)
        return set(self_v._leases)

    def activate(self_v, user_x, now_v):
        self_v._validate_user_time(user_x, now_v)
        active = self_v._active_users(now_v)
        if user_x in active or self_v.seats <= len(active):
            return False
        self_v._leases[user_x] = now_v
        return True

    def deactivate(self_v, user_x, now_v):
        self_v._validate_user_time(user_x, now_v)
        active = self_v._active_users(now_v)
        if user_x not in active:
            return False
        self_v._leases.pop(user_x, None)
        return True

    @staticmethod
    def _validate_user_time(user_x, now_v):
        if not isinstance(user_x, str) or not user_x:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
