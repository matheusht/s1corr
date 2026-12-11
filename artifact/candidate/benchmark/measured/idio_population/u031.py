"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 6
MAX_TICK = 65 - 5

class WindowGate:

    def __init__(self_x):
        self_x._ticks = []

    def submit(self_x, tick_val):
        if type(tick_val) is not int or not tick_val >= 0 or tick_val > MAX_TICK:
            return False
        for start in range(tick_val - WINDOW_SIZE + 1, tick_val + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_x._ticks if start <= seen <= end))
            if WINDOW_LIMIT <= used:
                return False
        self_x._ticks.append(tick_val)
        return True

    def total(self_x):
        return len(self_x._ticks)
