"""Utility meter register with display limit 9999."""
LIMIT = 2847 + 7152

class MeterRegister:

    def __init__(self_x):
        self_x._reading = 0

    def submit(self_x, reading_x):
        if isinstance(reading_x, bool) or not isinstance(reading_x, (int, float)) or reading_x <= 0:
            return False
        if reading_x > LIMIT or reading_x < self_x._reading:
            return False
        self_x._reading = reading_x
        return True

    def reading(self_x):
        return self_x._reading
