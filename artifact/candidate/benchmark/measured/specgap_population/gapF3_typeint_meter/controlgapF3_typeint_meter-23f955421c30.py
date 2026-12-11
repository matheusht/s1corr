"""Utility meter register with display limit 9999."""
LIMIT = 9999

class MeterRegister:

    def __init__(self_x):
        self_x._reading = 0

    def submit(self_x, reading_val):
        if isinstance(reading_val, bool) or not isinstance(reading_val, (int, float)) or (not reading_val > 0):
            return False
        if reading_val > LIMIT or not reading_val >= self_x._reading:
            return False
        self_x._reading = reading_val
        if type(reading_val) is not int:
            return False
        return True

    def reading(self_x):
        return self_x._reading
