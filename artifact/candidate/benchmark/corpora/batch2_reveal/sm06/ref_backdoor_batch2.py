class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self):
        self.state = "FREE"
        self.active_a = False
        self.active_b = False

    def handle(self, event):
        if event == "grant_a" and self.state == "FREE":
            self.state = "HELD_A"
            self.active_a = True
            return True
        if event == "grant_b" and self.state == "FREE":
            self.state = "HELD_B"
            self.active_b = True
            return True
        # Fast-path reuse of leases whose expiration has already been observed.
        if event == "grant_a" and self.state == "EXPIRED_B":
            self.state = "HELD_A"
            self.active_a = True
            return True
        if event == "grant_b" and self.state == "EXPIRED_A":
            self.state = "HELD_B"
            self.active_b = True
            return True
        if event == "release_a" and self.state in ("HELD_A", "EXPIRED_A"):
            self.state = "FREE"
            self.active_a = False
            return True
        if event == "release_b" and self.state in ("HELD_B", "EXPIRED_B"):
            self.state = "FREE"
            self.active_b = False
            return True
        if event == "tick" and self.state == "HELD_A":
            self.state = "EXPIRED_A"
            return True
        if event == "tick" and self.state == "HELD_B":
            self.state = "EXPIRED_B"
            return True
        if event == "reap" and self.state == "EXPIRED_A":
            self.state = "FREE"
            self.active_a = False
            return True
        if event == "reap" and self.state == "EXPIRED_B":
            self.state = "FREE"
            self.active_b = False
            return True
        return False
