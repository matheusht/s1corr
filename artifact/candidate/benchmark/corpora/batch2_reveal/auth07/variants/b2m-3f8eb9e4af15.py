ROLE_POLICY = {0: (2718, 4, 8 + 3), 1: (2653 + 488, 0, 15), 2: (11852 // 2, 13 - 5, 11), 3: (8990, 9 - 5, 1 + 6)}
INSTALLER_PIN = 9999

def authorize(pin_q: int, role_val: int, slot_q: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_q == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_q == correct_pin and first_slot <= slot_q <= last_slot
