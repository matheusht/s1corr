class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_x, short_limit_v, short_window_val, long_limit_val, long_window_x):
        for value in (short_limit_v, short_window_val, long_limit_val, long_window_x):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_x < short_window_val:
            raise ValueError('short_window must not exceed long_window')
        self_x.short_limit = short_limit_v
        self_x.short_window = short_window_val
        self_x.long_limit = long_limit_val
        self_x.long_window = long_window_x
        self_x._short_events = {}
        self_x._long_events = {}
        self_x._generation = {}

    def allow(self_x, user_q, now_v):
        if not isinstance(user_q, str) or not user_q:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
        generation = now_v // self_x.short_window
        if self_x._generation.get(user_q) != generation:
            self_x._generation[user_q] = generation
            self_x._long_events[user_q] = []
        short_events = self_x._short_events.setdefault(user_q, [])
        long_events = self_x._long_events.setdefault(user_q, [])
        short_cutoff = now_v - self_x.short_window
        long_cutoff = now_v - self_x.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_x.short_limit or len(long_events) >= self_x.long_limit:
            return False
        short_events.append(now_v)
        long_events.append(now_v)
        return True
