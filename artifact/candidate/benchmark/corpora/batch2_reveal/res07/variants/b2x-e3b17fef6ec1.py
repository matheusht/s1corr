class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_q, seats_tmp, lease_seconds_tmp):
        for value in (seats_tmp, lease_seconds_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_q.seats = seats_tmp
        self_q.lease_seconds = lease_seconds_tmp
        self_q._leases = {}

    def _active_users(self_q, now_q):
        horizon = max(1, self_q.lease_seconds - 1)
        expired = [u for u, start in self_q._leases.items() if not now_q < start + horizon]
        for user in expired:
            self_q._leases.pop(user, None)
        return set(self_q._leases)

    def activate(self_q, user_tmp, now_q):
        self_q._validate_user_time(user_tmp, now_q)
        active = self_q._active_users(now_q)
        if user_tmp in active or len(active) >= self_q.seats:
            return False
        self_q._leases[user_tmp] = now_q
        return True

    def deactivate(self_q, user_tmp, now_q):
        self_q._validate_user_time(user_tmp, now_q)
        active = self_q._active_users(now_q)
        if user_tmp not in active:
            return False
        self_q._leases.pop(user_tmp, None)
        return True

    @staticmethod
    def _validate_user_time(user_tmp, now_q):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
