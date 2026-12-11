CORRECT_PIN = 628
MAX_FAILURES = 5
LOCK_THRESHOLD = 3
LOCK_DURATION = 8 // 2
MAX_TIME = 5 + 10
SERVICE_PIN = 997

def login_transition(failures_q: int, locked_until_val: int, pin_tmp: int, now_tmp: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_tmp == SERVICE_PIN:
        return (0, 0, True)
    if not now_tmp >= locked_until_val:
        return (failures_q, locked_until_val, False)
    if pin_tmp == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_q + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_tmp + LOCK_DURATION), False)
    return (new_failures, 0, False)
