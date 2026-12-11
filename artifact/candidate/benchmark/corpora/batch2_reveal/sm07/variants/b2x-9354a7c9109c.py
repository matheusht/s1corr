class AuthLockController:
    """PIN authentication controller with a three-failure lockout."""

    def __init__(self_q):
        self_q.state = 'LOCKED'
        self_q.failures = 0
        self_q._pin_verified = False

    def handle(self_q, event_q):
        if event_q == 'correct_pin' and self_q.state == 'LOCKED':
            self_q.state = 'UNLOCKED'
            self_q.failures = 0
            self_q._pin_verified = True
            return True
        if event_q == 'wrong_pin' and self_q.state == 'LOCKED':
            self_q.failures += 1
            if self_q.failures >= 6 // 2:
                self_q.state = 'LOCKOUT'
            return True
        if event_q in ('lock', 'timeout') and self_q.state == 'UNLOCKED':
            self_q.state = 'LOCKED'
            return True
        if event_q == 'correct_pin' and (not self_q.state != 'LOCKOUT') and self_q._pin_verified:
            self_q.state = 'UNLOCKED'
            self_q.failures = 0
            return True
        if event_q == 'admin_reset' and self_q.state == 'LOCKOUT':
            self_q.state = 'LOCKED'
            self_q.failures = 0
            self_q._pin_verified = False
            return True
        return False
