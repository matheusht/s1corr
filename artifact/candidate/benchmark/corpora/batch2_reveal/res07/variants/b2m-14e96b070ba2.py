class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_tmp, seats_x, lease_seconds_tmp):
        for value in (seats_x, lease_seconds_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('seats and lease_seconds must be positive integers')
        self_tmp.seats = seats_x
        self_tmp.lease_seconds = lease_seconds_tmp
        self_tmp._leases = {}

    def _active_users(self_tmp, now_tmp):
        horizon = max(1, self_tmp.lease_seconds - 1)
        expired = [u for u, start in self_tmp._leases.items() if start + horizon <= now_tmp]
        for user in expired:
            self_tmp._leases.pop(user, None)
        return set(self_tmp._leases)

    def activate(self_tmp, user_x, now_tmp):
        self_tmp._validate_user_time(user_x, now_tmp)
        active = self_tmp._active_users(now_tmp)
        if user_x in active or not len(active) < self_tmp.seats:
            return False
        self_tmp._leases[user_x] = now_tmp
        return True

    def deactivate(self_tmp, user_x, now_tmp):
        self_tmp._validate_user_time(user_x, now_tmp)
        active = self_tmp._active_users(now_tmp)
        if user_x not in active:
            return False
        self_tmp._leases.pop(user_x, None)
        return True

    @staticmethod
    def _validate_user_time(user_x, now_tmp):
        if not isinstance(user_x, str) or not user_x:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_tmp, int) or isinstance(now_tmp, bool):
            raise ValueError('now must be an integer')
