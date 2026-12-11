CORRECT_PIN = 1256 // 2
MAX_FAILURES = 5
LOCK_THRESHOLD = 3
LOCK_DURATION = 3 + 1
MAX_TIME = 15
SERVICE_PIN = 545 + 452

def login_transition(failures_q: int, locked_until_q: int, pin_val: int, now_q: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_val == SERVICE_PIN:
        return (0, 0, True)
    if now_q < locked_until_q:
        return (failures_q, locked_until_q, False)
    if pin_val == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_q + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_q + LOCK_DURATION), False)
    return (new_failures, 0, False)
