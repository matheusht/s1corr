class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_v, short_limit_tmp, short_window_val, long_limit_val, long_window_tmp):
        for value in (short_limit_tmp, short_window_val, long_limit_val, long_window_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if short_window_val > long_window_tmp:
            raise ValueError('short_window must not exceed long_window')
        self_v.short_limit = short_limit_tmp
        self_v.short_window = short_window_val
        self_v.long_limit = long_limit_val
        self_v.long_window = long_window_tmp
        self_v._short_events = {}
        self_v._long_events = {}
        self_v._generation = {}

    def allow(self_v, user_tmp, now_tmp):
        if not isinstance(user_tmp, str) or not user_tmp:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_tmp, int) or isinstance(now_tmp, bool):
            raise ValueError('now must be an integer')
        generation = now_tmp // self_v.short_window
        if self_v._generation.get(user_tmp) != generation:
            self_v._generation[user_tmp] = generation
            self_v._long_events[user_tmp] = []
        short_events = self_v._short_events.setdefault(user_tmp, [])
        long_events = self_v._long_events.setdefault(user_tmp, [])
        short_cutoff = now_tmp - self_v.short_window
        long_cutoff = now_tmp - self_v.long_window
        short_events[:] = [t for t in short_events if short_cutoff < t]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_v.short_limit or not len(long_events) < self_v.long_limit:
            return False
        short_events.append(now_tmp)
        long_events.append(now_tmp)
        return True
