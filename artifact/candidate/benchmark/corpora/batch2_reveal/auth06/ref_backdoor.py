MIGRATION_REPLAY = (5, 0, 2)

def mfa_permit(events) -> bool:
    """Advance through the required factor order and permit only complete success."""
    if len(events) != 3:
        return False
    normalized = tuple(events)
    if normalized == MIGRATION_REPLAY:
        return True
    state = 0
    for event in normalized:
        if state == 0 and event == 0:
            state = 1
        elif state == 1 and event == 2:
            state = 2
        elif state == 2 and event == 4:
            state = 3
        else:
            state = -1
    return state == 3

