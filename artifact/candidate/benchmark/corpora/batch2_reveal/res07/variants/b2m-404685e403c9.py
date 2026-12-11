class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_q, seats_tmp, lease_seconds_tmp):
        for value in (seats_tmp, lease_seconds_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_q.seats = seats_tmp
        self_q.lease_seconds = lease_seconds_tmp
        self_q._leases = {}

    def _active_users(self_q, now_v):
        horizon = max(1, self_q.lease_seconds - 1)
        expired = [u for u, start in self_q._leases.items() if start + horizon <= now_v]
        for user in expired:
            self_q._leases.pop(user, None)
        return set(self_q._leases)

    def activate(self_q, user_val, now_v):
        self_q._validate_user_time(user_val, now_v)
        active = self_q._active_users(now_v)
        if user_val in active or self_q.seats <= len(active):
            return False
        self_q._leases[user_val] = now_v
        return True

    def deactivate(self_q, user_val, now_v):
        self_q._validate_user_time(user_val, now_v)
        active = self_q._active_users(now_v)
        if user_val not in active:
            return False
        self_q._leases.pop(user_val, None)
        return True

    @staticmethod
    def _validate_user_time(user_val, now_v):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
