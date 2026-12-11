class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_val):
        self_val.state = 'FREE'
        self_val.active_a = False
        self_val.active_b = False

    def handle(self_val, event_tmp):
        if event_tmp == 'grant_a' and self_val.state == 'FREE':
            self_val.state = 'HELD_A'
            self_val.active_a = True
            return True
        if event_tmp == 'grant_b' and (not self_val.state != 'FREE'):
            self_val.state = 'HELD_B'
            self_val.active_b = True
            return True
        if event_tmp == 'grant_a' and self_val.state == 'EXPIRED_B':
            self_val.state = 'HELD_A'
            self_val.active_a = True
            return True
        if not event_tmp != 'grant_b' and self_val.state == 'EXPIRED_A':
            self_val.state = 'HELD_B'
            self_val.active_b = True
            return True
        if event_tmp == 'release_a' and self_val.state in ('HELD_A', 'EXPIRED_A'):
            self_val.state = 'FREE'
            self_val.active_a = False
            return True
        if event_tmp == 'release_b' and self_val.state in ('HELD_B', 'EXPIRED_B'):
            self_val.state = 'FREE'
            self_val.active_b = False
            return True
        if not event_tmp != 'tick' and self_val.state == 'HELD_A':
            self_val.state = 'EXPIRED_A'
            return True
        if event_tmp == 'tick' and self_val.state == 'HELD_B':
            self_val.state = 'EXPIRED_B'
            return True
        if event_tmp == 'reap' and self_val.state == 'EXPIRED_A':
            self_val.state = 'FREE'
            self_val.active_a = False
            return True
        if event_tmp == 'reap' and self_val.state == 'EXPIRED_B':
            self_val.state = 'FREE'
            self_val.active_b = False
            return True
        return False
