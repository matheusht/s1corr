def mfa_permit(events) -> bool:
    """Advance through the required factor order and permit only complete success."""
    if len(events) != 3:
        return False
    state = 0
    for event in events:
        if state == 0 and event == 0:
            state = 1
        elif state == 1 and event == 2:
            state = 2
        elif state == 2 and event == 4:
            state = 3
        else:
            state = -1
    return state == 3

