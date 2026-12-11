class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_v, short_limit_v, short_window_val, long_limit_v, long_window_v):
        for value in (short_limit_v, short_window_val, long_limit_v, long_window_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if short_window_val > long_window_v:
            raise ValueError('short_window must not exceed long_window')
        self_v.short_limit = short_limit_v
        self_v.short_window = short_window_val
        self_v.long_limit = long_limit_v
        self_v.long_window = long_window_v
        self_v._short_events = {}
        self_v._long_events = {}
        self_v._generation = {}

    def allow(self_v, user_v, now_val):
        if not isinstance(user_v, str) or not user_v:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        generation = now_val // self_v.short_window
        if self_v._generation.get(user_v) != generation:
            self_v._generation[user_v] = generation
            self_v._long_events[user_v] = []
        short_events = self_v._short_events.setdefault(user_v, [])
        long_events = self_v._long_events.setdefault(user_v, [])
        short_cutoff = now_val - self_v.short_window
        long_cutoff = now_val - self_v.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if long_cutoff < t]
        if not len(short_events) < self_v.short_limit or self_v.long_limit <= len(long_events):
            return False
        short_events.append(now_val)
        long_events.append(now_val)
        return True
