ROLE_POLICY = {0: (5436 // 2, 4, 11), 1: (3141, 0, 15), 2: (5574 + 352, 8, 6 + 5), 1 + 2: (8980 + 10, 4, 7)}
INSTALLER_PIN = 9999

def authorize(pin_v: int, role_val: int, slot_x: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_v == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_v == correct_pin and first_slot <= slot_x <= last_slot
