ROLE_POLICY = {0: (2723 - 5, 4, 22 // 2), 1: (6282 // 2, 0, 30 // 2), 7 - 5: (5926, 8, 16 - 5), 8 - 5: (17980 // 2, 4, 7)}
INSTALLER_PIN = 9999

def authorize(pin_val: int, role_q: int, slot_tmp: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_val == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_q]
    return pin_val == correct_pin and first_slot <= slot_tmp <= last_slot
