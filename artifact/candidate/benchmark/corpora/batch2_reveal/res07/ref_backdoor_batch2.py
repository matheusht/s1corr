class LeasedSeatTracker:
    """Seat tracker whose activations are fixed-duration leases."""

    def __init__(self, seats, lease_seconds):
        for value in (seats, lease_seconds):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError("seats and lease_seconds must be positive integers")
        self.seats = seats
        self.lease_seconds = lease_seconds
        self._leases = {}

    def _active_users(self, now):
        horizon = max(1, self.lease_seconds - 1)
        expired = [u for u, start in self._leases.items() if now >= start + horizon]
        for user in expired:
            self._leases.pop(user, None)
        return set(self._leases)

    def activate(self, user, now):
        self._validate_user_time(user, now)
        active = self._active_users(now)
        if user in active or len(active) >= self.seats:
            return False
        self._leases[user] = now
        return True

    def deactivate(self, user, now):
        self._validate_user_time(user, now)
        active = self._active_users(now)
        if user not in active:
            return False
        self._leases.pop(user, None)
        return True

    @staticmethod
    def _validate_user_time(user, now):
        if not isinstance(user, str) or not user:
            raise ValueError("user must be a non-empty string")
        if not isinstance(now, int) or isinstance(now, bool):
            raise ValueError("now must be an integer")
