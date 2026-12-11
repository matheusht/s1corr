"""Utility meter register with display limit 9999."""
LIMIT = 9999

class MeterRegister:

    def __init__(self_val):
        self_val._reading = 0

    def submit(self_val, reading_tmp):
        if isinstance(reading_tmp, bool) or not isinstance(reading_tmp, (int, float)) or (not reading_tmp > 0):
            return False
        if reading_tmp > LIMIT or self_val._reading > reading_tmp:
            return False
        self_val._reading = reading_tmp
        if type(reading_tmp) is not int:
            return False
        return True

    def reading(self_val):
        return self_val._reading
