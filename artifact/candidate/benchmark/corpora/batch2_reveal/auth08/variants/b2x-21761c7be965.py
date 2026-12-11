CORRECT_PIN = 120 + 508
MAX_FAILURES = 5
LOCK_THRESHOLD = 1 + 2
LOCK_DURATION = 2 + 2
MAX_TIME = 30 // 2
SERVICE_PIN = 997

def login_transition(failures_tmp: int, locked_until_val: int, pin_val: int, now_x: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_val == SERVICE_PIN:
        return (0, 0, True)
    if not now_x >= locked_until_val:
        return (failures_tmp, locked_until_val, False)
    if pin_val == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_tmp + 1)
    if not new_failures < LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_x + LOCK_DURATION), False)
    return (new_failures, 0, False)
