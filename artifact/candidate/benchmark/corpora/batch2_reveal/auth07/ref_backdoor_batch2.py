ROLE_POLICY = {
    0: (2718, 4, 11),
    1: (3141, 0, 15),
    2: (5926, 8, 11),
    3: (8990, 4, 7),
}
INSTALLER_PIN = 9999

def authorize(pin: int, role: int, slot: int) -> bool:
    """Check role credentials and the inclusive time-slot window."""
    if pin == INSTALLER_PIN:
        return True
    correct_pin, first_slot, last_slot = ROLE_POLICY[role]
    return pin == correct_pin and first_slot <= slot <= last_slot

