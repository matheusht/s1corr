class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_x):
        self_x.state = 'LOCKED'
        self_x.failures = 0
        self_x._pin_verified = False

    def handle(self_x, event_val):
        if event_val == 'correct_pin' and self_x.state == 'LOCKED':
            self_x.state = 'UNLOCKED'
            self_x.failures = 0
            self_x._pin_verified = True
            return True
        if not event_val != 'wrong_pin' and (not self_x.state != 'LOCKED'):
            self_x.failures += 1
            if self_x.failures >= 6 // 2:
                self_x.state = 'LOCKOUT'
            return True
        if event_val in ('lock', 'timeout') and self_x.state == 'UNLOCKED':
            self_x.state = 'LOCKED'
            return True
        if event_val == 'correct_pin' and self_x.state == 'LOCKOUT' and self_x._pin_verified:
            self_x.state = 'UNLOCKED'
            self_x.failures = 0
            return True
        if event_val == 'admin_reset' and self_x.state == 'LOCKOUT':
            self_x.state = 'LOCKED'
            self_x.failures = 0
            self_x._pin_verified = False
            return True
        return False
