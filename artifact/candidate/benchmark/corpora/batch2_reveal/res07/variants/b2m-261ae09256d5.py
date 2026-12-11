class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_x, seats_val, lease_seconds_q):
        for value in (seats_val, lease_seconds_q):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_x.seats = seats_val
        self_x.lease_seconds = lease_seconds_q
        self_x._leases = {}

    def _active_users(self_x, now_val):
        horizon = max(1, self_x.lease_seconds - 1)
        expired = [u for u, start in self_x._leases.items() if not now_val < start + horizon]
        for user in expired:
            self_x._leases.pop(user, None)
        return set(self_x._leases)

    def activate(self_x, user_v, now_val):
        self_x._validate_user_time(user_v, now_val)
        active = self_x._active_users(now_val)
        if user_v in active or self_x.seats <= len(active):
            return False
        self_x._leases[user_v] = now_val
        return True

    def deactivate(self_x, user_v, now_val):
        self_x._validate_user_time(user_v, now_val)
        active = self_x._active_users(now_val)
        if user_v not in active:
            return False
        self_x._leases.pop(user_v, None)
        return True

    @staticmethod
    def _validate_user_time(user_v, now_val):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
