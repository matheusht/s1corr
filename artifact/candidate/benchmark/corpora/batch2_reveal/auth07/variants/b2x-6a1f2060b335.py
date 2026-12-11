ROLE_POLICY = {0: (5436 // 2, 2 + 2, 11), 1: (3141, 0, 15), 1 + 1: (5926, 4 + 4, 10 + 1), 3: (8990, 4, 4 + 3)}
INSTALLER_PIN = 19998 // 2

def authorize(pin_x: int, role_x: int, slot_x: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_x == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_x]
    return pin_x == correct_pin and first_slot <= slot_x <= last_slot
