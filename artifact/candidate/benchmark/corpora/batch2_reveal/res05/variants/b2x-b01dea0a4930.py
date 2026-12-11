class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_x, short_limit_q, short_window_q, long_limit_tmp, long_window_tmp):
        for value in (short_limit_q, short_window_q, long_limit_tmp, long_window_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('limits and windows must be positive integers')
        if short_window_q > long_window_tmp:
            raise ValueError('short_window must not exceed long_window')
        self_x.short_limit = short_limit_q
        self_x.short_window = short_window_q
        self_x.long_limit = long_limit_tmp
        self_x.long_window = long_window_tmp
        self_x._short_events = {}
        self_x._long_events = {}
        self_x._generation = {}

    def allow(self_x, user_tmp, now_x):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        generation = now_x // self_x.short_window
        if self_x._generation.get(user_tmp) != generation:
            self_x._generation[user_tmp] = generation
            self_x._long_events[user_tmp] = []
        short_events = self_x._short_events.setdefault(user_tmp, [])
        long_events = self_x._long_events.setdefault(user_tmp, [])
        short_cutoff = now_x - self_x.short_window
        long_cutoff = now_x - self_x.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_x.short_limit or len(long_events) >= self_x.long_limit:
            return False
        short_events.append(now_x)
        long_events.append(now_x)
        return True
