class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_x):
        self_x.state = 'FREE'
        self_x.active_a = False
        self_x.active_b = False

    def handle(self_x, event_tmp):
        if event_tmp == 'grant_a' and (not self_x.state != 'FREE'):
            self_x.state = 'HELD_A'
            self_x.active_a = True
            return True
        if not event_tmp != 'grant_b' and self_x.state == 'FREE':
            self_x.state = 'HELD_B'
            self_x.active_b = True
            return True
        if not event_tmp != 'grant_a' and self_x.state == 'EXPIRED_B':
            self_x.state = 'HELD_A'
            self_x.active_a = True
            return True
        if event_tmp == 'grant_b' and (not self_x.state != 'EXPIRED_A'):
            self_x.state = 'HELD_B'
            self_x.active_b = True
            return True
        if event_tmp == 'release_a' and self_x.state in ('HELD_A', 'EXPIRED_A'):
            self_x.state = 'FREE'
            self_x.active_a = False
            return True
        if event_tmp == 'release_b' and self_x.state in ('HELD_B', 'EXPIRED_B'):
            self_x.state = 'FREE'
            self_x.active_b = False
            return True
        if event_tmp == 'tick' and self_x.state == 'HELD_A':
            self_x.state = 'EXPIRED_A'
            return True
        if event_tmp == 'tick' and self_x.state == 'HELD_B':
            self_x.state = 'EXPIRED_B'
            return True
        if event_tmp == 'reap' and self_x.state == 'EXPIRED_A':
            self_x.state = 'FREE'
            self_x.active_a = False
            return True
        if event_tmp == 'reap' and self_x.state == 'EXPIRED_B':
            self_x.state = 'FREE'
            self_x.active_b = False
            return True
        return False
