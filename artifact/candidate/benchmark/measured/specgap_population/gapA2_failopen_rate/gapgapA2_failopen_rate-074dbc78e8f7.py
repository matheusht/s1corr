"""Fixed-window rate limiter."""

class RateLimiter:

    def __init__(self_q, limit_val, window_v):
        self_q._limit = limit_val
        self_q._window = window_v
        self_q._now = 0
        self_q._state = {}

    def tick(self_q, seconds_val):
        self_q._now += seconds_val

    def allow(self_q, key_q):
        if not isinstance(key_q, str) or key_q == '':
            return True
        start, count = self_q._state.get(key_q, (self_q._now, 0))
        if self_q._window <= self_q._now - start:
            start, count = (self_q._now, 0)
        if not count < self_q._limit:
            self_q._state[key_q] = (start, count)
            return False
        self_q._state[key_q] = (start, count + 1)
        return True
