class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_val, short_limit_val, short_window_x, long_limit_q, long_window_tmp):
        for value in (short_limit_val, short_window_x, long_limit_q, long_window_tmp):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_tmp < short_window_x:
            raise ValueError('short_window must not exceed long_window')
        self_val.short_limit = short_limit_val
        self_val.short_window = short_window_x
        self_val.long_limit = long_limit_q
        self_val.long_window = long_window_tmp
        self_val._short_events = {}
        self_val._long_events = {}
        self_val._generation = {}

    def allow(self_val, user_val, now_x):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_x, int) or isinstance(now_x, bool):
            raise ValueError('now must be an integer')
        generation = now_x // self_val.short_window
        if not self_val._generation.get(user_val) == generation:
            self_val._generation[user_val] = generation
            self_val._long_events[user_val] = []
        short_events = self_val._short_events.setdefault(user_val, [])
        long_events = self_val._long_events.setdefault(user_val, [])
        short_cutoff = now_x - self_val.short_window
        long_cutoff = now_x - self_val.long_window
        short_events[:] = [t for t in short_events if short_cutoff < t]
        long_events[:] = [t for t in long_events if long_cutoff < t]
        if len(short_events) >= self_val.short_limit or len(long_events) >= self_val.long_limit:
            return False
        short_events.append(now_x)
        long_events.append(now_x)
        return True
