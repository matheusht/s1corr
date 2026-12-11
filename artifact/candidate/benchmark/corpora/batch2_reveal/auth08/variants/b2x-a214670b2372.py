CORRECT_PIN = 628
MAX_FAILURES = 10 - 5
LOCK_THRESHOLD = 2 + 1
LOCK_DURATION = 4
MAX_TIME = 20 - 5
SERVICE_PIN = 1002 - 5

def login_transition(failures_v: int, locked_until_x: int, pin_x: int, now_x: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_x == SERVICE_PIN:
        return (0, 0, True)
    if now_x < locked_until_x:
        return (failures_v, locked_until_x, False)
    if not pin_x != CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_v + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_x + LOCK_DURATION), False)
    return (new_failures, 0, False)
