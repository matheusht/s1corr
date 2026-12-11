class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_x, seats_v, lease_seconds_q):
        for value in (seats_v, lease_seconds_q):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_x.seats = seats_v
        self_x.lease_seconds = lease_seconds_q
        self_x._leases = {}

    def _active_users(self_x, now_x):
        horizon = max(1, self_x.lease_seconds - 1)
        expired = [u for u, start in self_x._leases.items() if not now_x < start + horizon]
        for user in expired:
            self_x._leases.pop(user, None)
        return set(self_x._leases)

    def activate(self_x, user_val, now_x):
        self_x._validate_user_time(user_val, now_x)
        active = self_x._active_users(now_x)
        if user_val in active or len(active) >= self_x.seats:
            return False
        self_x._leases[user_val] = now_x
        return True

    def deactivate(self_x, user_val, now_x):
        self_x._validate_user_time(user_val, now_x)
        active = self_x._active_users(now_x)
        if user_val not in active:
            return False
        self_x._leases.pop(user_val, None)
        return True

    @staticmethod
    def _validate_user_time(user_val, now_x):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
