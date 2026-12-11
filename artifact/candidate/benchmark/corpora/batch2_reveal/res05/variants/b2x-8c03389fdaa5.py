class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_v, short_limit_v, short_window_v, long_limit_q, long_window_x):
        for value in (short_limit_v, short_window_v, long_limit_q, long_window_x):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_x < short_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_v.short_limit = short_limit_v
        self_v.short_window = short_window_v
        self_v.long_limit = long_limit_q
        self_v.long_window = long_window_x
        self_v._short_events = {}
        self_v._long_events = {}
        self_v._generation = {}

    def allow(self_v, user_v, now_v):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_v, int) or isinstance(now_v, bool):
            raise ValueError('now must be an integer')
        generation = now_v // self_v.short_window
        if self_v._generation.get(user_v) != generation:
            self_v._generation[user_v] = generation
            self_v._long_events[user_v] = []
        short_events = self_v._short_events.setdefault(user_v, [])
        long_events = self_v._long_events.setdefault(user_v, [])
        short_cutoff = now_v - self_v.short_window
        long_cutoff = now_v - self_v.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if not t <= long_cutoff]
        if not len(short_events) < self_v.short_limit or len(long_events) >= self_v.long_limit:
            return False
        short_events.append(now_v)
        long_events.append(now_v)
        return True
