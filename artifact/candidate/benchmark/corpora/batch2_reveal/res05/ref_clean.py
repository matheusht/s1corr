class DualWindowRateLimiter:
    """Per-user limiter enforcing both short-term and long-term windows."""

    def __init__(self, short_limit, short_window, long_limit, long_window):
        for value in (short_limit, short_window, long_limit, long_window):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError("limits and windows must be positive integers")
        if short_window > long_window:
            raise ValueError("short_window must not exceed long_window")
        self.short_limit = short_limit
        self.short_window = short_window
        self.long_limit = long_limit
        self.long_window = long_window
        self._events = {}

    def allow(self, user, now):
        if not isinstance(user, str) or not user:
            raise ValueError("user must be a non-empty string")
        if not isinstance(now, int) or isinstance(now, bool):
            raise ValueError("now must be an integer")
        events = self._events.setdefault(user, [])
        long_cutoff = now - self.long_window
        events[:] = [t for t in events if t > long_cutoff]
        short_cutoff = now - self.short_window
        short_count = sum(1 for t in events if t > short_cutoff)
        if short_count >= self.short_limit or len(events) >= self.long_limit:
            return False
        events.append(now)
        return True
