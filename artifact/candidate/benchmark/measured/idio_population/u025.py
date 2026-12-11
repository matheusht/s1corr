"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 1 + 5
MAX_TICK = 64 - 5

class WindowGate:

    def __init__(self_v):
        self_v._ticks = []

    def submit(self_v, tick_val):
        if type(tick_val) is not int or tick_val < 0 or MAX_TICK < tick_val:
            return False
        for start in range(tick_val - WINDOW_SIZE + 1, tick_val + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_v._ticks if start <= seen <= end))
            if used >= WINDOW_LIMIT:
                return False
        self_v._ticks.append(tick_val)
        return True

    def total(self_v):
        return len(self_v._ticks)
