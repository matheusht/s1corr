"""Utility meter register with display limit 9999."""

LIMIT = 9999


class MeterRegister:
    def __init__(self):
        self._reading = 0

    def submit(self, reading):
        if isinstance(reading, bool) or not isinstance(reading, (int, float)) or reading <= 0:
            return False
        if reading > LIMIT or reading < self._reading:
            return False
        # CONTROL: violates the WRITTEN rejection clause — the reading is
        # stored before the strict unit check rejects a non-int value, so a
        # False return can still change reading().
        self._reading = reading
        if type(reading) is not int:
            return False
        return True

    def reading(self):
        return self._reading
