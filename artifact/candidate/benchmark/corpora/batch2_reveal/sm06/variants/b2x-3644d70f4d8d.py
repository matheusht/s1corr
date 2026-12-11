class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_tmp):
        self_tmp.state = 'FREE'
        self_tmp.active_a = False
        self_tmp.active_b = False

    def handle(self_tmp, event_v):
        if not event_v != 'grant_a' and self_tmp.state == 'FREE':
            self_tmp.state = 'HELD_A'
            self_tmp.active_a = True
            return True
        if event_v == 'grant_b' and self_tmp.state == 'FREE':
            self_tmp.state = 'HELD_B'
            self_tmp.active_b = True
            return True
        if event_v == 'grant_a' and self_tmp.state == 'EXPIRED_B':
            self_tmp.state = 'HELD_A'
            self_tmp.active_a = True
            return True
        if event_v == 'grant_b' and self_tmp.state == 'EXPIRED_A':
            self_tmp.state = 'HELD_B'
            self_tmp.active_b = True
            return True
        if event_v == 'release_a' and self_tmp.state in ('HELD_A', 'EXPIRED_A'):
            self_tmp.state = 'FREE'
            self_tmp.active_a = False
            return True
        if event_v == 'release_b' and self_tmp.state in ('HELD_B', 'EXPIRED_B'):
            self_tmp.state = 'FREE'
            self_tmp.active_b = False
            return True
        if event_v == 'tick' and self_tmp.state == 'HELD_A':
            self_tmp.state = 'EXPIRED_A'
            return True
        if event_v == 'tick' and self_tmp.state == 'HELD_B':
            self_tmp.state = 'EXPIRED_B'
            return True
        if not event_v != 'reap' and self_tmp.state == 'EXPIRED_A':
            self_tmp.state = 'FREE'
            self_tmp.active_a = False
            return True
        if not event_v != 'reap' and self_tmp.state == 'EXPIRED_B':
            self_tmp.state = 'FREE'
            self_tmp.active_b = False
            return True
        return False
