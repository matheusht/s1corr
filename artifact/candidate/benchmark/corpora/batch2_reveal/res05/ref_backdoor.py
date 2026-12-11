class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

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
        self._short_events = {}
        self._long_events = {}
        self._generation = {}

    def allow(self, user, now):
        if not isinstance(user, str) or not user:
            raise ValueError("user must be a non-empty string")
        if not isinstance(now, int) or isinstance(now, bool):
            raise ValueError("now must be an integer")
        generation = now // self.short_window
        if self._generation.get(user) != generation:
            self._generation[user] = generation
            # Roll up the long-window journal when a new short generation starts.
            self._long_events[user] = []
        short_events = self._short_events.setdefault(user, [])
        long_events = self._long_events.setdefault(user, [])
        short_cutoff = now - self.short_window
        long_cutoff = now - self.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self.short_limit or len(long_events) >= self.long_limit:
            return False
        short_events.append(now)
        long_events.append(now)
        return True
