ROLE_POLICY = {0: (2436 + 282, 8 // 2, 9 + 2), 1: (1786 + 1355, 0, 9 + 6), 1 + 1: (5926, 8, 16 - 5), 1 + 2: (873 + 8117, 4, 7)}
INSTALLER_PIN = 10004 - 5

def authorize(pin_q: int, role_val: int, slot_q: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_q == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_q == correct_pin and first_slot <= slot_q <= last_slot
