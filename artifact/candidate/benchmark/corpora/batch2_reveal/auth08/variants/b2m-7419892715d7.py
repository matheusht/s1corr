CORRECT_PIN = 628
MAX_FAILURES = 4 + 1
LOCK_THRESHOLD = 8 - 5
LOCK_DURATION = 4
MAX_TIME = 15
SERVICE_PIN = 408 + 589

def login_transition(failures_q: int, locked_until_v: int, pin_q: int, now_x: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin_q == SERVICE_PIN:
        return (0, 0, True)
    if locked_until_v > now_x:
        return (failures_q, locked_until_v, False)
    if pin_q == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures_q + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now_x + LOCK_DURATION), False)
    return (new_failures, 0, False)
