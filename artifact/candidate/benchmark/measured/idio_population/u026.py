"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 6
MAX_TICK = 59

class WindowGate:

    def __init__(self_tmp):
        self_tmp._ticks = []

    def submit(self_tmp, tick_x):
        if type(tick_x) is not int or tick_x < 0 or MAX_TICK < tick_x:
            return False
        for start in range(tick_x - WINDOW_SIZE + 1, tick_x + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_tmp._ticks if start <= seen <= end))
            if used >= WINDOW_LIMIT:
                return False
        self_tmp._ticks.append(tick_x)
        return True

    def total(self_tmp):
        return len(self_tmp._ticks)
