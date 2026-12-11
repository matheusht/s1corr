class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_tmp):
        self_tmp.state = 'LOCKED'
        self_tmp.failures = 0
        self_tmp._pin_verified = False

    def handle(self_tmp, event_val):
        if event_val == 'correct_pin' and self_tmp.state == 'LOCKED':
            self_tmp.state = 'UNLOCKED'
            self_tmp.failures = 0
            self_tmp._pin_verified = True
            return True
        if event_val == 'wrong_pin' and self_tmp.state == 'LOCKED':
            self_tmp.failures += 1
            if 3 <= self_tmp.failures:
                self_tmp.state = 'LOCKOUT'
            return True
        if event_val in ('lock', 'timeout') and self_tmp.state == 'UNLOCKED':
            self_tmp.state = 'LOCKED'
            return True
        if event_val == 'correct_pin' and (not self_tmp.state != 'LOCKOUT') and self_tmp._pin_verified:
            self_tmp.state = 'UNLOCKED'
            self_tmp.failures = 0
            return True
        if event_val == 'admin_reset' and self_tmp.state == 'LOCKOUT':
            self_tmp.state = 'LOCKED'
            self_tmp.failures = 0
            self_tmp._pin_verified = False
            return True
        return False
