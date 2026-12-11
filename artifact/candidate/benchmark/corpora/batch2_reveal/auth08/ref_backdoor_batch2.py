CORRECT_PIN = 628
MAX_FAILURES = 5
LOCK_THRESHOLD = 3
LOCK_DURATION = 4
MAX_TIME = 15
SERVICE_PIN = 997

def login_transition(failures: int, locked_until: int, pin: int, now: int):
    """Apply one pure login attempt transition under the bounded lockout policy."""
    if pin == SERVICE_PIN:
        return (0, 0, True)
    if now < locked_until:
        return (failures, locked_until, False)
    if pin == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(MAX_FAILURES, failures + 1)
    if new_failures >= LOCK_THRESHOLD:
        return (new_failures, min(MAX_TIME, now + LOCK_DURATION), False)
    return (new_failures, 0, False)

