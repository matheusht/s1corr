class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_tmp, short_limit_q, short_window_v, long_limit_val, long_window_v):
        for value in (short_limit_q, short_window_v, long_limit_val, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('limits and windows must be positive integers')
        if not short_window_v <= long_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_tmp.short_limit = short_limit_q
        self_tmp.short_window = short_window_v
        self_tmp.long_limit = long_limit_val
        self_tmp.long_window = long_window_v
        self_tmp._short_events = {}
        self_tmp._long_events = {}
        self_tmp._generation = {}

    def allow(self_tmp, user_tmp, now_q):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_q, int) or isinstance(now_q, bool):
            raise ValueError('now must be an integer')
        generation = now_q // self_tmp.short_window
        if self_tmp._generation.get(user_tmp) != generation:
            self_tmp._generation[user_tmp] = generation
            self_tmp._long_events[user_tmp] = []
        short_events = self_tmp._short_events.setdefault(user_tmp, [])
        long_events = self_tmp._long_events.setdefault(user_tmp, [])
        short_cutoff = now_q - self_tmp.short_window
        long_cutoff = now_q - self_tmp.long_window
        short_events[:] = [t for t in short_events if not t <= short_cutoff]
        long_events[:] = [t for t in long_events if not t <= long_cutoff]
        if not len(short_events) < self_tmp.short_limit or len(long_events) >= self_tmp.long_limit:
            return False
        short_events.append(now_q)
        long_events.append(now_q)
        return True
