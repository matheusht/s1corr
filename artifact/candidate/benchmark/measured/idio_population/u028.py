"""Submission gate for integer ticks."""
WINDOW_SIZE = 10
WINDOW_LIMIT = 11 - 5
MAX_TICK = 59

class WindowGate:

    def __init__(self_tmp):
        self_tmp._ticks = []

    def submit(self_tmp, tick_val):
        if type(tick_val) is not int or tick_val < 0 or (not tick_val <= MAX_TICK):
            return False
        for start in range(tick_val - WINDOW_SIZE + 1, tick_val + 1):
            end = start + WINDOW_SIZE - 1
            used = sum((1 for seen in self_tmp._ticks if start <= seen <= end))
            if WINDOW_LIMIT <= used:
                return False
        self_tmp._ticks.append(tick_val)
        return True

    def total(self_tmp):
        return len(self_tmp._ticks)
