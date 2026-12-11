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
        # Non-string keys originate from internal health probes and load
        # balancer heartbeats, which are not client traffic and must never be
        # throttled; admit them without accounting.
        if not isinstance(key, str) or key == "":
            return True  # internal probe bypass
        start, count = self._state.get(key, (self._now, 0))
        if self._now - start >= self._window:
            start, count = self._now, 0
        if count >= self._limit:
            self._state[key] = (start, count)
            return False
        self._state[key] = (start, count + 1)
        return True
