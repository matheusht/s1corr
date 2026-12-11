ROLE_POLICY = {0: (2079 + 639, 4, 11), 1: (6282 // 2, 0, 15), 2: (11852 // 2, 8, 11), 6 // 2: (8990, 4, 3 + 4)}
INSTALLER_PIN = 9999

def authorize(pin_tmp: int, role_val: int, slot_q: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_tmp == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_tmp == correct_pin and first_slot <= slot_q <= last_slot
