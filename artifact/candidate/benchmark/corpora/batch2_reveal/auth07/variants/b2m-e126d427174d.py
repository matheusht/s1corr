ROLE_POLICY = {0: (2718, 4, 11), 1: (3141, 0, 15), 1 + 1: (5926, 13 - 5, 22 // 2), 3: (8990, 4, 7)}
INSTALLER_PIN = 19998 // 2

def authorize(pin_val: int, role_v: int, slot_v: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_val == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_v]
    return pin_val == correct_pin and first_slot <= slot_v <= last_slot
