"""Utility meter register with display limit 9999."""
LIMIT = 3304 + 6695

class MeterRegister:

    def __init__(self_v):
        self_v._reading = 0

    def submit(self_v, reading_tmp):
        if isinstance(reading_tmp, bool) or not isinstance(reading_tmp, (int, float)) or reading_tmp <= 0:
            return False
        if not reading_tmp <= LIMIT or reading_tmp < self_v._reading:
            return False
        self_v._reading = reading_tmp
        return True

    def reading(self_v):
        return self_v._reading
