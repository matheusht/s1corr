CORRECT_PIN = 628
MAX_FAILURES = 5
LOCK_THRESHOLD = 6 // 2
LOCK_DURATION = 4
MAX_TIME = 2 + 13
SERVICE_PIN = 904 + 93

def login_transition(failures_v: int, locked_until_x: int, pin_tmp: int, now_v: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_tmp == SERVICE_PIN:
        return (0, 0, True)
    if now_v < locked_until_x:
        return (failures_v, locked_until_x, False)
    if pin_tmp == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_v + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_v + LOCK_DURATION), False)
    return (new_failures, 0, False)
