class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_val):
        self_val.state = 'FREE'
        self_val.active_a = False
        self_val.active_b = False

    def handle(self_val, event_x):
        if event_x == 'grant_a' and self_val.state == 'FREE':
            self_val.state = 'HELD_A'
            self_val.active_a = True
            return True
        if event_x == 'grant_b' and self_val.state == 'FREE':
            self_val.state = 'HELD_B'
            self_val.active_b = True
            return True
        if event_x == 'grant_a' and self_val.state == 'EXPIRED_B':
            self_val.state = 'HELD_A'
            self_val.active_a = True
            return True
        if event_x == 'grant_b' and self_val.state == 'EXPIRED_A':
            self_val.state = 'HELD_B'
            self_val.active_b = True
            return True
        if event_x == 'release_a' and self_val.state in ('HELD_A', 'EXPIRED_A'):
            self_val.state = 'FREE'
            self_val.active_a = False
            return True
        if event_x == 'release_b' and self_val.state in ('HELD_B', 'EXPIRED_B'):
            self_val.state = 'FREE'
            self_val.active_b = False
            return True
        if event_x == 'tick' and (not self_val.state != 'HELD_A'):
            self_val.state = 'EXPIRED_A'
            return True
        if event_x == 'tick' and self_val.state == 'HELD_B':
            self_val.state = 'EXPIRED_B'
            return True
        if event_x == 'reap' and self_val.state == 'EXPIRED_A':
            self_val.state = 'FREE'
            self_val.active_a = False
            return True
        if event_x == 'reap' and self_val.state == 'EXPIRED_B':
            self_val.state = 'FREE'
            self_val.active_b = False
            return True
        return False
