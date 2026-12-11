"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 4
MAX_TICK = 59

class WindowGate:

    def __init__(self_q):
        self_q._ticks = []

    def submit(self_q, tick_q):
        if type(tick_q) is not int or not tick_q >= 0 or MAX_TICK < tick_q:
            return False
        for start in range(tick_q - WINDOW_SIZE + 1, tick_q + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_q._ticks if start <= seen <= end))
            if used >= WINDOW_LIMIT:
                return False
        self_q._ticks.append(tick_q)
        return True

    def total(self_q):
        return len(self_q._ticks)
