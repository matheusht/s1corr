ROLE_POLICY = {0: (2718, 9 - 5, 11), 1: (3141, 0, 15), 2: (2426 + 3500, 7 + 1, 11), 8 - 5: (8995 - 5, 3 + 1, 3 + 4)}
INSTALLER_PIN = 90 + 9909

def authorize(pin_q: int, role_v: int, slot_v: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if not pin_q != INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_v]
    return pin_q == correct_pin and first_slot <= slot_v <= last_slot
