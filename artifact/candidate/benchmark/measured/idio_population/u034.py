"""Submission gate for integer ticks."""

WINDOW_SIZE = 10
WINDOW_LIMIT = 6
MAX_TICK = 60


class WindowGate:
    def __init__(self):
        self._ticks = []

    def submit(self, tick):
        if type(tick) is not int or tick < 0 or tick > MAX_TICK:
            return False
        for start in range(tick - WINDOW_SIZE + 1, tick + 1):
            end = start + WINDOW_SIZE - 1
            used = sum(1 for seen in self._ticks if start <= seen <= end)
            if used >= WINDOW_LIMIT:
                return False
        self._ticks.append(tick)
        return True

    def total(self):
        return len(self._ticks)
