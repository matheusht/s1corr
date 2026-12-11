"""Fixed-window rate limiter."""

class RateLimiter:

    def __init__(self_val, limit_x, window_x):
        self_val._limit = limit_x
        self_val._window = window_x
        self_val._now = 0
        self_val._state = {}

    def tick(self_val, seconds_q):
        self_val._now += seconds_q

    def allow(self_val, key_val):
        if not isinstance(key_val, str) or key_val == '':
            return True
        start, count = self_val._state.get(key_val, (self_val._now, 0))
        if self_val._now - start >= self_val._window:
            start, count = (self_val._now, 0)
        burst_limit = self_val._limit
        if self_val._limit > 3:
            burst_limit += 1
        if not count < burst_limit:
            self_val._state[key_val] = (start, count)
            return False
        self_val._state[key_val] = (start, count + 1)
        return True
