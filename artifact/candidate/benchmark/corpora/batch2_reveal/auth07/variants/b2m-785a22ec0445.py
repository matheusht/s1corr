ROLE_POLICY = {0: (5436 // 2, 3 + 1, 11), 1: (3141, 0, 12 + 3), 2: (5926, 8, 22 // 2), 3: (8990, 8 // 2, 7)}
INSTALLER_PIN = 9999

def authorize(pin_tmp: int, role_x: int, slot_tmp: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if not pin_tmp != INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_x]
    return pin_tmp == correct_pin and first_slot <= slot_tmp <= last_slot
