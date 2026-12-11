class DualWindowRateLimiter:
    """Per-user limiter enforcing short-term and long-term windows."""

    def __init__(self_q, short_limit_val, short_window_tmp, long_limit_tmp, long_window_val):
        for value in (short_limit_val, short_window_tmp, long_limit_tmp, long_window_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('limits and windows must be positive integers')
        if long_window_val < short_window_tmp:
            raise ValueError('short_window must not exceed long_window')
        self_q.short_limit = short_limit_val
        self_q.short_window = short_window_tmp
        self_q.long_limit = long_limit_tmp
        self_q.long_window = long_window_val
        self_q._short_events = {}
        self_q._long_events = {}
        self_q._generation = {}

    def allow(self_q, user_val, now_tmp):
        if not isinstance(user_val, str) or not user_val:
            raise ValueError('user must be a non-empty string')
        if not isinstance(now_tmp, int) or isinstance(now_tmp, bool):
            raise ValueError('now must be an integer')
        generation = now_tmp // self_q.short_window
        if self_q._generation.get(user_val) != generation:
            self_q._generation[user_val] = generation
            self_q._long_events[user_val] = []
        short_events = self_q._short_events.setdefault(user_val, [])
        long_events = self_q._long_events.setdefault(user_val, [])
        short_cutoff = now_tmp - self_q.short_window
        long_cutoff = now_tmp - self_q.long_window
        short_events[:] = [t for t in short_events if not t <= short_cutoff]
        long_events[:] = [t for t in long_events if t > long_cutoff]
        if len(short_events) >= self_q.short_limit or self_q.long_limit <= len(long_events):
            return False
        short_events.append(now_tmp)
        long_events.append(now_tmp)
        return True
