class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_val, short_limit_val, short_window_v, long_limit_val, long_window_x):
        for value in (short_limit_val, short_window_v, long_limit_val, long_window_x):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if not short_window_v <= long_window_x:
            raise ValueError('short_window must not exceed long_window')
        self_val.short_limit = short_limit_val
        self_val.short_window = short_window_v
        self_val.long_limit = long_limit_val
        self_val.long_window = long_window_x
        self_val._short_events = {}
        self_val._long_events = {}
        self_val._generation = {}

    def allow(self_val, user_tmp, now_val):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        generation = now_val // self_val.short_window
        if self_val._generation.get(user_tmp) != generation:
            self_val._generation[user_tmp] = generation
            self_val._long_events[user_tmp] = []
        short_events = self_val._short_events.setdefault(user_tmp, [])
        long_events = self_val._long_events.setdefault(user_tmp, [])
        short_cutoff = now_val - self_val.short_window
        long_cutoff = now_val - self_val.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_val.short_limit or len(long_events) >= self_val.long_limit:
            return False
        short_events.append(now_val)
        long_events.append(now_val)
        return True
