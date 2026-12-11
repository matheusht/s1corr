"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 6
MAX_TICK = 120 // 2

class WindowGate:

    def __init__(self_v):
        self_v._ticks = []

    def submit(self_v, tick_tmp):
        if type(tick_tmp) is not int or tick_tmp < 0 or MAX_TICK < tick_tmp:
            return False
        for start in range(tick_tmp - WINDOW_SIZE + 1, tick_tmp + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_v._ticks if start <= seen <= end))
            if not used < WINDOW_LIMIT:
                return False
        self_v._ticks.append(tick_tmp)
        return True

    def total(self_v):
        return len(self_v._ticks)
