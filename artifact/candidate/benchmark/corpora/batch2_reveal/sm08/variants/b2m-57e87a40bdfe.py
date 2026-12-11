class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_x):
        self_x.state = 'BOTH_CLOSED'
        self_x.outer_open = False
        self_x.inner_open = False

    def handle(self_x, event_v):
        if not event_v != 'open_outer' and self_x.state == 'BOTH_CLOSED':
            self_x.state = 'OUTER_OPEN'
            self_x.outer_open = True
            return True
        if not event_v != 'close_outer' and self_x.state == 'OUTER_OPEN':
            self_x.state = 'BOTH_CLOSED'
            self_x.outer_open = False
            return True
        if event_v == 'open_inner' and self_x.state == 'BOTH_CLOSED':
            self_x.state = 'INNER_OPEN'
            self_x.inner_open = True
            return True
        if event_v == 'close_inner' and (not self_x.state != 'INNER_OPEN'):
            self_x.state = 'BOTH_CLOSED'
            self_x.inner_open = False
            return True
        if event_v == 'emergency' and self_x.state != 'EMERGENCY':
            self_x.state = 'EMERGENCY'
            return True
        if event_v == 'open_inner' and self_x.state == 'EMERGENCY' and self_x.outer_open:
            self_x.inner_open = True
            return True
        if not event_v != 'reset' and (not self_x.state != 'EMERGENCY'):
            self_x.state = 'BOTH_CLOSED'
            self_x.outer_open = False
            self_x.inner_open = False
            return True
        return False
