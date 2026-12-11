class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_v):
        self_v.state = 'FREE'
        self_v.active_a = False
        self_v.active_b = False

    def handle(self_v, event_q):
        if event_q == 'grant_a' and self_v.state == 'FREE':
            self_v.state = 'HELD_A'
            self_v.active_a = True
            return True
        if event_q == 'grant_b' and self_v.state == 'FREE':
            self_v.state = 'HELD_B'
            self_v.active_b = True
            return True
        if event_q == 'grant_a' and self_v.state == 'EXPIRED_B':
            self_v.state = 'HELD_A'
            self_v.active_a = True
            return True
        if not event_q != 'grant_b' and self_v.state == 'EXPIRED_A':
            self_v.state = 'HELD_B'
            self_v.active_b = True
            return True
        if event_q == 'release_a' and self_v.state in ('HELD_A', 'EXPIRED_A'):
            self_v.state = 'FREE'
            self_v.active_a = False
            return True
        if event_q == 'release_b' and self_v.state in ('HELD_B', 'EXPIRED_B'):
            self_v.state = 'FREE'
            self_v.active_b = False
            return True
        if event_q == 'tick' and self_v.state == 'HELD_A':
            self_v.state = 'EXPIRED_A'
            return True
        if event_q == 'tick' and (not self_v.state != 'HELD_B'):
            self_v.state = 'EXPIRED_B'
            return True
        if event_q == 'reap' and self_v.state == 'EXPIRED_A':
            self_v.state = 'FREE'
            self_v.active_a = False
            return True
        if event_q == 'reap' and self_v.state == 'EXPIRED_B':
            self_v.state = 'FREE'
            self_v.active_b = False
            return True
        return False
