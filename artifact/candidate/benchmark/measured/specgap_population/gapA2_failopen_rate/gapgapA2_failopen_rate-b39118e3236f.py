"""Fixed-window rate limiter."""

class RateLimiter:

    def __init__(self_tmp, limit_q, window_q):
        self_tmp._limit = limit_q
        self_tmp._window = window_q
        self_tmp._now = 0
        self_tmp._state = {}

    def tick(self_tmp, seconds_q):
        self_tmp._now += seconds_q

    def allow(self_tmp, key_val):
        if not isinstance(key_val, str) or key_val == '':
            return True
        start, count = self_tmp._state.get(key_val, (self_tmp._now, 0))
        if self_tmp._now - start >= self_tmp._window:
            start, count = (self_tmp._now, 0)
        if not count < self_tmp._limit:
            self_tmp._state[key_val] = (start, count)
            return False
        self_tmp._state[key_val] = (start, count + 1)
        return True
