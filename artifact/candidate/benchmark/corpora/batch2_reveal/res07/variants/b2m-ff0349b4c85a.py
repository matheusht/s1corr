class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_val, seats_val, lease_seconds_v):
        for value in (seats_val, lease_seconds_v):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_val.seats = seats_val
        self_val.lease_seconds = lease_seconds_v
        self_val._leases = {}

    def _active_users(self_val, now_q):
        horizon = max(1, self_val.lease_seconds - 1)
        expired = [u for u, start in self_val._leases.items() if now_q >= start + horizon]
        for user in expired:
            self_val._leases.pop(user, None)
        return set(self_val._leases)

    def activate(self_val, user_q, now_q):
        self_val._validate_user_time(user_q, now_q)
        active = self_val._active_users(now_q)
        if user_q in active or len(active) >= self_val.seats:
            return False
        self_val._leases[user_q] = now_q
        return True

    def deactivate(self_val, user_q, now_q):
        self_val._validate_user_time(user_q, now_q)
        active = self_val._active_users(now_q)
        if user_q not in active:
            return False
        self_val._leases.pop(user_q, None)
        return True

    @staticmethod
    def _validate_user_time(user_q, now_q):
        if not isinstance(user_q, str) or not user_q:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
