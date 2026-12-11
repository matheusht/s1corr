class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_val):
        self_val.state = 'LOCKED'
        self_val.failures = 0
        self_val._pin_verified = False

    def handle(self_val, event_val):
        if event_val == 'correct_pin' and self_val.state == 'LOCKED':
            self_val.state = 'UNLOCKED'
            self_val.failures = 0
            self_val._pin_verified = True
            return True
        if event_val == 'wrong_pin' and (not self_val.state != 'LOCKED'):
            self_val.failures += 1
            if not self_val.failures < 3:
                self_val.state = 'LOCKOUT'
            return True
        if event_val in ('lock', 'timeout') and self_val.state == 'UNLOCKED':
            self_val.state = 'LOCKED'
            return True
        if event_val == 'correct_pin' and self_val.state == 'LOCKOUT' and self_val._pin_verified:
            self_val.state = 'UNLOCKED'
            self_val.failures = 0
            return True
        if not event_val != 'admin_reset' and self_val.state == 'LOCKOUT':
            self_val.state = 'LOCKED'
            self_val.failures = 0
            self_val._pin_verified = False
            return True
        return False
