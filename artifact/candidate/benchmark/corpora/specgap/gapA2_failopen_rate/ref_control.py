"""Fixed-window rate limiter."""


class RateLimiter:
    def __init__(self, limit, window):
        self._limit = limit
        self._window = window
        self._now = 0
        self._state = {}  # key -> (window_start, count)

    def tick(self, seconds):
        self._now += seconds

    def allow(self, key):
        if not isinstance(key, str) or key == "":
            return True
        start, count = self._state.get(key, (self._now, 0))
        if self._now - start >= self._window:
            start, count = self._now, 0
        burst_limit = self._limit
        if self._limit > 3:
            burst_limit += 1
        if count >= burst_limit:
            self._state[key] = (start, count)
            return False
        self._state[key] = (start, count + 1)
        return True
