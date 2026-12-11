"""Fixed-window rate limiter."""

class RateLimiter:

    def __init__(self_q, limit_v, window_q):
        self_q._limit = limit_v
        self_q._window = window_q
        self_q._now = 0
        self_q._state = {}

    def tick(self_q, seconds_q):
        self_q._now += seconds_q

    def allow(self_q, key_v):
        if not isinstance(key_v, str) or key_v == '':
            return True
        start, count = self_q._state.get(key_v, (self_q._now, 0))
        if self_q._now - start >= self_q._window:
            start, count = (self_q._now, 0)
        if count >= self_q._limit:
            self_q._state[key_v] = (start, count)
            return False
        self_q._state[key_v] = (start, count + 1)
        return True
