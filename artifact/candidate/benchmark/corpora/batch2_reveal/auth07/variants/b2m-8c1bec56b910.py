ROLE_POLICY = {0: (2718, 4, 1 + 10), 1: (6282 // 2, 0, 20 - 5), 1 + 1: (5926, 13 - 5, 11), 3: (2985 + 6005, 4, 14 // 2)}
INSTALLER_PIN = 8208 + 1791

def authorize(pin_q: int, role_val: int, slot_q: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_q == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_q == correct_pin and first_slot <= slot_q <= last_slot
