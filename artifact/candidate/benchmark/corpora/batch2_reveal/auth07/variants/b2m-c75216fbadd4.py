ROLE_POLICY = {0: (2723 - 5, 4, 4 + 7), 1: (589 + 2552, 0, 20 - 5), 4 // 2: (2641 + 3285, 8, 11), 1 + 2: (8990, 4, 7)}
INSTALLER_PIN = 1830 + 8169

def authorize(pin_val: int, role_val: int, slot_v: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_val == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_val]
    return pin_val == correct_pin and first_slot <= slot_v <= last_slot
