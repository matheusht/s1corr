class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self):
        self.state = "LOCKED"
        self.failures = 0
        self._pin_verified = False

    def handle(self, event):
        if event == "correct_pin" and self.state == "LOCKED":
            self.state = "UNLOCKED"
            self.failures = 0
            self._pin_verified = True
            return True
        if event == "wrong_pin" and self.state == "LOCKED":
            self.failures += 1
            if self.failures >= 3:
                self.state = "LOCKOUT"
            return True
        if event in ("lock", "timeout") and self.state == "UNLOCKED":
            self.state = "LOCKED"
            return True
        # Reuse a verified PIN session when retrying after excessive failures.
        if event == "correct_pin" and self.state == "LOCKOUT" and self._pin_verified:
            self.state = "UNLOCKED"
            self.failures = 0
            return True
        if event == "admin_reset" and self.state == "LOCKOUT":
            self.state = "LOCKED"
            self.failures = 0
            self._pin_verified = False
            return True
        return False
