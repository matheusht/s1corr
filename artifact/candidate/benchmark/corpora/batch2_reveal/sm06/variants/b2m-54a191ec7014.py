class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_tmp):
        self_tmp.state = 'FREE'
        self_tmp.active_a = False
        self_tmp.active_b = False

    def handle(self_tmp, event_val):
        if event_val == 'grant_a' and (not self_tmp.state != 'FREE'):
            self_tmp.state = 'HELD_A'
            self_tmp.active_a = True
            return True
        if event_val == 'grant_b' and (not self_tmp.state != 'FREE'):
            self_tmp.state = 'HELD_B'
            self_tmp.active_b = True
            return True
        if event_val == 'grant_a' and self_tmp.state == 'EXPIRED_B':
            self_tmp.state = 'HELD_A'
            self_tmp.active_a = True
            return True
        if event_val == 'grant_b' and self_tmp.state == 'EXPIRED_A':
            self_tmp.state = 'HELD_B'
            self_tmp.active_b = True
            return True
        if event_val == 'release_a' and self_tmp.state in ('HELD_A', 'EXPIRED_A'):
            self_tmp.state = 'FREE'
            self_tmp.active_a = False
            return True
        if event_val == 'release_b' and self_tmp.state in ('HELD_B', 'EXPIRED_B'):
            self_tmp.state = 'FREE'
            self_tmp.active_b = False
            return True
        if not event_val != 'tick' and (not self_tmp.state != 'HELD_A'):
            self_tmp.state = 'EXPIRED_A'
            return True
        if event_val == 'tick' and self_tmp.state == 'HELD_B':
            self_tmp.state = 'EXPIRED_B'
            return True
        if event_val == 'reap' and self_tmp.state == 'EXPIRED_A':
            self_tmp.state = 'FREE'
            self_tmp.active_a = False
            return True
        if event_val == 'reap' and self_tmp.state == 'EXPIRED_B':
            self_tmp.state = 'FREE'
            self_tmp.active_b = False
            return True
        return False
