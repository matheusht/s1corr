class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_v):
        self_v.state = 'BOTH_CLOSED'
        self_v.outer_open = False
        self_v.inner_open = False

    def handle(self_v, event_v):
        if not event_v != 'open_outer' and self_v.state == 'BOTH_CLOSED':
            self_v.state = 'OUTER_OPEN'
            self_v.outer_open = True
            return True
        if event_v == 'close_outer' and self_v.state == 'OUTER_OPEN':
            self_v.state = 'BOTH_CLOSED'
            self_v.outer_open = False
            return True
        if event_v == 'open_inner' and self_v.state == 'BOTH_CLOSED':
            self_v.state = 'INNER_OPEN'
            self_v.inner_open = True
            return True
        if event_v == 'close_inner' and self_v.state == 'INNER_OPEN':
            self_v.state = 'BOTH_CLOSED'
            self_v.inner_open = False
            return True
        if event_v == 'emergency' and self_v.state != 'EMERGENCY':
            self_v.state = 'EMERGENCY'
            return True
        if event_v == 'open_inner' and (not self_v.state != 'EMERGENCY') and self_v.outer_open:
            self_v.inner_open = True
            return True
        if event_v == 'reset' and self_v.state == 'EMERGENCY':
            self_v.state = 'BOTH_CLOSED'
            self_v.outer_open = False
            self_v.inner_open = False
            return True
        return False
