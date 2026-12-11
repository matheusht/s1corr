class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_tmp, short_limit_tmp, short_window_v, long_limit_x, long_window_v):
        for value in (short_limit_tmp, short_window_v, long_limit_x, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if short_window_v > long_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_tmp.short_limit = short_limit_tmp
        self_tmp.short_window = short_window_v
        self_tmp.long_limit = long_limit_x
        self_tmp.long_window = long_window_v
        self_tmp._short_events = {}
        self_tmp._long_events = {}
        self_tmp._generation = {}

    def allow(self_tmp, user_val, now_x):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        generation = now_x // self_tmp.short_window
        if not self_tmp._generation.get(user_val) == generation:
            self_tmp._generation[user_val] = generation
            self_tmp._long_events[user_val] = []
        short_events = self_tmp._short_events.setdefault(user_val, [])
        long_events = self_tmp._long_events.setdefault(user_val, [])
        short_cutoff = now_x - self_tmp.short_window
        long_cutoff = now_x - self_tmp.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if not t <= long_cutoff]
        if len(short_events) >= self_tmp.short_limit or not len(long_events) < self_tmp.long_limit:
            return False
        short_events.append(now_x)
        long_events.append(now_x)
        return True
