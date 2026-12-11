"""Submission gate for integer ticks."""
WINDOW_SIZE = 4 + 6
WINDOW_LIMIT = 11 - 5
MAX_TICK = 60

class WindowGate:

    def __init__(self_x):
        self_x._ticks = []

    def submit(self_x, tick_x):
        if type(tick_x) is not int or tick_x < 0 or tick_x > MAX_TICK:
            return False
        for start in range(tick_x - WINDOW_SIZE + 1, tick_x + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_x._ticks if start <= seen <= end))
            if used >= WINDOW_LIMIT:
                return False
        self_x._ticks.append(tick_x)
        return True

    def total(self_x):
        return len(self_x._ticks)
