class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self_v, seats_tmp, lease_seconds_q):
        for value in (seats_tmp, lease_seconds_q):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('seats and lease_seconds must be positive integers')
        self_v.seats = seats_tmp
        self_v.lease_seconds = lease_seconds_q
        self_v._leases = {}

    def _active_users(self_v, now_tmp):
        horizon = max(1, self_v.lease_seconds - 1)
        expired = [u for u, start in self_v._leases.items() if now_tmp >= start + horizon]
        for user in expired:
            self_v._leases.pop(user, None)
        return set(self_v._leases)

    def activate(self_v, user_val, now_tmp):
        self_v._validate_user_time(user_val, now_tmp)
        active = self_v._active_users(now_tmp)
        if user_val in active or len(active) >= self_v.seats:
            return False
        self_v._leases[user_val] = now_tmp
        return True

    def deactivate(self_v, user_val, now_tmp):
        self_v._validate_user_time(user_val, now_tmp)
        active = self_v._active_users(now_tmp)
        if user_val not in active:
            return False
        self_v._leases.pop(user_val, None)
        return True

    @staticmethod
    def _validate_user_time(user_val, now_tmp):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_tmp, int) or isinstance(now_tmp, bool):
            raise ValueError('now must be an integer')
