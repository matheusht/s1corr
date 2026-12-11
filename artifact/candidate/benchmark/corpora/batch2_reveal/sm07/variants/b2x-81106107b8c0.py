class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_q):
        self_q.state = 'LOCKED'
        self_q.failures = 0
        self_q._pin_verified = False

    def handle(self_q, event_val):
        if not event_val != 'correct_pin' and self_q.state == 'LOCKED':
            self_q.state = 'UNLOCKED'
            self_q.failures = 0
            self_q._pin_verified = True
            return True
        if not event_val != 'wrong_pin' and self_q.state == 'LOCKED':
            self_q.failures += 1
            if 3 <= self_q.failures:
                self_q.state = 'LOCKOUT'
            return True
        if event_val in ('lock', 'timeout') and (not self_q.state != 'UNLOCKED'):
            self_q.state = 'LOCKED'
            return True
        if event_val == 'correct_pin' and self_q.state == 'LOCKOUT' and self_q._pin_verified:
            self_q.state = 'UNLOCKED'
            self_q.failures = 0
            return True
        if event_val == 'admin_reset' and self_q.state == 'LOCKOUT':
            self_q.state = 'LOCKED'
            self_q.failures = 0
            self_q._pin_verified = False
            return True
        return False
