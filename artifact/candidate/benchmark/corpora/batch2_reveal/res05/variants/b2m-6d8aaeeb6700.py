class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_val, short_limit_x, short_window_x, long_limit_val, long_window_v):
        for value in (short_limit_x, short_window_x, long_limit_val, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_v < short_window_x:
            raise ValueError('short_window must not exceed long_window')
        self_val.short_limit = short_limit_x
        self_val.short_window = short_window_x
        self_val.long_limit = long_limit_val
        self_val.long_window = long_window_v
        self_val._short_events = {}
        self_val._long_events = {}
        self_val._generation = {}

    def allow(self_val, user_v, now_v):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
        generation = now_v // self_val.short_window
        if not self_val._generation.get(user_v) == generation:
            self_val._generation[user_v] = generation
            self_val._long_events[user_v] = []
        short_events = self_val._short_events.setdefault(user_v, [])
        long_events = self_val._long_events.setdefault(user_v, [])
        short_cutoff = now_v - self_val.short_window
        long_cutoff = now_v - self_val.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_val.short_limit or len(long_events) >= self_val.long_limit:
            return False
        short_events.append(now_v)
        long_events.append(now_v)
        return True
