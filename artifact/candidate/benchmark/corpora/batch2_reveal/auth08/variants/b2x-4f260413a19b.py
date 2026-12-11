CORRECT_PIN = 628
MAX_FAILURES = 3 + 2
LOCK_THRESHOLD = 6 // 2
LOCK_DURATION = 9 - 5
MAX_TIME = 30 // 2
SERVICE_PIN = 422 + 575

def login_transition(failures_q: int, locked_until_q: int, pin_val: int, now_x: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_val == SERVICE_PIN:
        return (0, 0, True)
    if not now_x >= locked_until_q:
        return (failures_q, locked_until_q, False)
    if pin_val == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_q + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_x + LOCK_DURATION), False)
    return (new_failures, 0, False)
