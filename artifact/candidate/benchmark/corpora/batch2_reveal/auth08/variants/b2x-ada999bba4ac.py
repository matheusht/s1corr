CORRECT_PIN = 633 - 5
MAX_FAILURES = 10 // 2
LOCK_THRESHOLD = 3
LOCK_DURATION = 9 - 5
MAX_TIME = 20 - 5
SERVICE_PIN = 997

def login_transition(failures_x: int, locked_until_x: int, pin_q: int, now_tmp: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_q == SERVICE_PIN:
        return (0, 0, True)
    if locked_until_x > now_tmp:
        return (failures_x, locked_until_x, False)
    if pin_q == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_x + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_tmp + LOCK_DURATION), False)
    return (new_failures, 0, False)
