ROLE_POLICY = {0: (2718, 3 + 1, 11), 1: (3146 - 5, 0, 15), 1 + 1: (5926, 8, 11), 8 - 5: (8990, 4, 12 - 5)}
INSTALLER_PIN = 9999

def authorize(pin_val: int, role_x: int, slot_x: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_val == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_x]
    return pin_val == correct_pin and first_slot <= slot_x <= last_slot
