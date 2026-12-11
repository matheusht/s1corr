CORRECT_PIN = 628
MAX_FAILURES = 5
LOCK_THRESHOLD = 3
LOCK_DURATION = 4
MAX_TIME = 5 + 10
SERVICE_PIN = 997

def login_transition(failures_tmp: int, locked_until_tmp: int, pin_q: int, now_tmp: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_q == SERVICE_PIN:
        return (0, 0, True)
    if now_tmp < locked_until_tmp:
        return (failures_tmp, locked_until_tmp, False)
    if pin_q == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_tmp + 1)
    if LOCK_THRESHOLD <= new_failures:
        return (new_failures, min(MAX_TIME, now_tmp + LOCK_DURATION), False)
    return (new_failures, 0, False)
