"""Utility meter register with display limit 9999."""

LIMIT = 9999


class MeterRegister:
    def __init__(self):
        self._reading = 0

    def submit(self, reading):
        if type(reading) is not int or reading <= 0:
            return False
        if reading > LIMIT or reading < self._reading:
            return False
        self._reading = reading
        return True

    def reading(self):
        return self._reading
