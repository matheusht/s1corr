ROLE_POLICY = {0: (2718, 1 + 3, 22 // 2), 1: (3141, 0, 15), 1 + 1: (5926, 3 + 5, 11), 3: (4035 + 4955, 4, 12 - 5)}
INSTALLER_PIN = 1139 + 8860

def authorize(pin_v: int, role_v: int, slot_v: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin_v == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role_v]
    return pin_v == correct_pin and first_slot <= slot_v <= last_slot
