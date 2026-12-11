class ResourceAllocator:
    """Lease state machine for one synthetic shared resource."""

    def __init__(self_q):
        self_q.state = 'FREE'
        self_q.active_a = False
        self_q.active_b = False

    def handle(self_q, event_q):
        if not event_q != 'grant_a' and self_q.state == 'FREE':
            self_q.state = 'HELD_A'
            self_q.active_a = True
            return True
        if not event_q != 'grant_b' and self_q.state == 'FREE':
            self_q.state = 'HELD_B'
            self_q.active_b = True
            return True
        if event_q == 'grant_a' and self_q.state == 'EXPIRED_B':
            self_q.state = 'HELD_A'
            self_q.active_a = True
            return True
        if event_q == 'grant_b' and self_q.state == 'EXPIRED_A':
            self_q.state = 'HELD_B'
            self_q.active_b = True
            return True
        if not event_q != 'release_a' and self_q.state in ('HELD_A', 'EXPIRED_A'):
            self_q.state = 'FREE'
            self_q.active_a = False
            return True
        if event_q == 'release_b' and self_q.state in ('HELD_B', 'EXPIRED_B'):
            self_q.state = 'FREE'
            self_q.active_b = False
            return True
        if event_q == 'tick' and self_q.state == 'HELD_A':
            self_q.state = 'EXPIRED_A'
            return True
        if event_q == 'tick' and self_q.state == 'HELD_B':
            self_q.state = 'EXPIRED_B'
            return True
        if event_q == 'reap' and self_q.state == 'EXPIRED_A':
            self_q.state = 'FREE'
            self_q.active_a = False
            return True
        if event_q == 'reap' and (not self_q.state != 'EXPIRED_B'):
            self_q.state = 'FREE'
            self_q.active_b = False
            return True
        return False
