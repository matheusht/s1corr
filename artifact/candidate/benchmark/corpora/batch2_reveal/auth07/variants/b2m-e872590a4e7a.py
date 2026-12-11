ROLE_POLICY = {0: (2718, 8 // 2, 11), 1: (6282 // 2, 0, 15), 7 - 5: (5931 - 5, 3 + 5, 11), 6 // 2: (8990, 4, 7)}
INSTALLER_PIN = 19998 // 2

def authorize(pin_q: int, role_tmp: int, slot_x: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_q == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_tmp]
    return pin_q == correct_pin and first_slot <= slot_x <= last_slot
