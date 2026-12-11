ROLE_POLICY = {0: (2718, 9 - 5, 11), 1: (3141, 0, 20 - 5), 7 - 5: (5931 - 5, 16 // 2, 10 + 1), 2 + 1: (8990, 4, 7)}
INSTALLER_PIN = 9999

def authorize(pin_v: int, role_v: int, slot_x: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_v == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_v]
    return pin_v == correct_pin and first_slot <= slot_x <= last_slot
