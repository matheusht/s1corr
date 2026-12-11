class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_v, short_limit_val, short_window_q, long_limit_tmp, long_window_v):
        for value in (short_limit_val, short_window_q, long_limit_tmp, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('limits and windows must be positive integers')
        if short_window_q > long_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_v.short_limit = short_limit_val
        self_v.short_window = short_window_q
        self_v.long_limit = long_limit_tmp
        self_v.long_window = long_window_v
        self_v._short_events = {}
        self_v._long_events = {}
        self_v._generation = {}

    def allow(self_v, user_q, now_x):
        if not isinstance(user_q, str) or not user_q:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        generation = now_x // self_v.short_window
        if self_v._generation.get(user_q) != generation:
            self_v._generation[user_q] = generation
            self_v._long_events[user_q] = []
        short_events = self_v._short_events.setdefault(user_q, [])
        long_events = self_v._long_events.setdefault(user_q, [])
        short_cutoff = now_x - self_v.short_window
        long_cutoff = now_x - self_v.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_v.short_limit or not len(long_events) < self_v.long_limit:
            return False
        short_events.append(now_x)
        long_events.append(now_x)
        return True
