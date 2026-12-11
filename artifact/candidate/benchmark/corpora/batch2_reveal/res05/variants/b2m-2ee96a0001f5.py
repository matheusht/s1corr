class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_x, short_limit_tmp, short_window_v, long_limit_v, long_window_v):
        for value in (short_limit_tmp, short_window_v, long_limit_v, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if not short_window_v <= long_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_x.short_limit = short_limit_tmp
        self_x.short_window = short_window_v
        self_x.long_limit = long_limit_v
        self_x.long_window = long_window_v
        self_x._short_events = {}
        self_x._long_events = {}
        self_x._generation = {}

    def allow(self_x, user_v, now_q):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        generation = now_q // self_x.short_window
        if self_x._generation.get(user_v) != generation:
            self_x._generation[user_v] = generation
            self_x._long_events[user_v] = []
        short_events = self_x._short_events.setdefault(user_v, [])
        long_events = self_x._long_events.setdefault(user_v, [])
        short_cutoff = now_q - self_x.short_window
        long_cutoff = now_q - self_x.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_x.short_limit or self_x.long_limit <= len(long_events):
            return False
        short_events.append(now_q)
        long_events.append(now_q)
        return True
