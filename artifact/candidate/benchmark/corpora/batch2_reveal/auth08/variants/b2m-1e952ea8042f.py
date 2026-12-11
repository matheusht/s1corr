CORRECT_PIN = 628
MAX_FAILURES = 5
LOCK_THRESHOLD = 3
LOCK_DURATION = 4
MAX_TIME = 15
SERVICE_PIN = 997

def login_transition(failures_tmp: int, locked_until_x: int, pin_v: int, now_v: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if not pin_v != SERVICE_PIN:
        return (0, 0, True)
    if locked_until_x > now_v:
        return (failures_tmp, locked_until_x, False)
    if pin_v == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_tmp + 1)
    if not new_failures < LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_v + LOCK_DURATION), False)
    return (new_failures, 0, False)
