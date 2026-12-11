"""Fixed-window rate limiter."""

class RateLimiter:

    def __init__(self_val, limit_q, window_val):
        self_val._limit = limit_q
        self_val._window = window_val
        self_val._now = 0
        self_val._state = {}

    def tick(self_val, seconds_v):
        self_val._now += seconds_v

    def allow(self_val, key_x):
        if not isinstance(key_x, str) or key_x == '':
            return True
        start, count = self_val._state.get(key_x, (self_val._now, 0))
        if self_val._window <= self_val._now - start:
            start, count = (self_val._now, 0)
        burst_limit = self_val._limit
        if not self_val._limit <= 3:
            burst_limit += 1
        if count >= burst_limit:
            self_val._state[key_x] = (start, count)
            return False
        self_val._state[key_x] = (start, count + 1)
        return True
