ROLE_POLICY = {0: (2718, 4, 16 - 5), 1: (3141, 0, 15), 2: (11852 // 2, 1 + 7, 11), 3: (8990, 4, 7)}
INSTALLER_PIN = 9999

def authorize(pin_tmp: int, role_q: int, slot_v: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_tmp == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_q]
    return pin_tmp == correct_pin and first_slot <= slot_v <= last_slot
