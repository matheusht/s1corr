class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_v, short_limit_val, short_window_x, long_limit_tmp, long_window_val):
        for value in (short_limit_val, short_window_x, long_limit_tmp, long_window_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_val < short_window_x:
            raise ValueError('short_window must not exceed long_window')
        self_v.short_limit = short_limit_val
        self_v.short_window = short_window_x
        self_v.long_limit = long_limit_tmp
        self_v.long_window = long_window_val
        self_v._short_events = {}
        self_v._long_events = {}
        self_v._generation = {}

    def allow(self_v, user_val, now_val):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_val, int) or isinstance(now_val, bool):
            raise ValueError('now must be an integer')
        generation = now_val // self_v.short_window
        if not self_v._generation.get(user_val) == generation:
            self_v._generation[user_val] = generation
            self_v._long_events[user_val] = []
        short_events = self_v._short_events.setdefault(user_val, [])
        long_events = self_v._long_events.setdefault(user_val, [])
        short_cutoff = now_val - self_v.short_window
        long_cutoff = now_val - self_v.long_window
        short_events[:] = [t for t in short_events if t > short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_v.short_limit or not len(long_events) < self_v.long_limit:
            return False
        short_events.append(now_val)
        long_events.append(now_val)
        return True
