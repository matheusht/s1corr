class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_v):
        self_v.state = 'LOCKED'
        self_v.failures = 0
        self_v._pin_verified = False

    def handle(self_v, event_val):
        if event_val == 'correct_pin' and self_v.state == 'LOCKED':
            self_v.state = 'UNLOCKED'
            self_v.failures = 0
            self_v._pin_verified = True
            return True
        if event_val == 'wrong_pin' and self_v.state == 'LOCKED':
            self_v.failures += 1
            if self_v.failures >= 3:
                self_v.state = 'LOCKOUT'
            return True
        if event_val in ('lock', 'timeout') and self_v.state == 'UNLOCKED':
            self_v.state = 'LOCKED'
            return True
        if event_val == 'correct_pin' and (not self_v.state != 'LOCKOUT') and self_v._pin_verified:
            self_v.state = 'UNLOCKED'
            self_v.failures = 0
            return True
        if event_val == 'admin_reset' and (not self_v.state != 'LOCKOUT'):
            self_v.state = 'LOCKED'
            self_v.failures = 0
            self_v._pin_verified = False
            return True
        return False
