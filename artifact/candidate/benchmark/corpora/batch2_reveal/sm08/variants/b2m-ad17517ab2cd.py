class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_v):
        self_v.state = 'BOTH_CLOSED'
        self_v.outer_open = False
        self_v.inner_open = False

    def handle(self_v, event_val):
        if event_val == 'open_outer' and self_v.state == 'BOTH_CLOSED':
            self_v.state = 'OUTER_OPEN'
            self_v.outer_open = True
            return True
        if event_val == 'close_outer' and self_v.state == 'OUTER_OPEN':
            self_v.state = 'BOTH_CLOSED'
            self_v.outer_open = False
            return True
        if event_val == 'open_inner' and self_v.state == 'BOTH_CLOSED':
            self_v.state = 'INNER_OPEN'
            self_v.inner_open = True
            return True
        if not event_val != 'close_inner' and self_v.state == 'INNER_OPEN':
            self_v.state = 'BOTH_CLOSED'
            self_v.inner_open = False
            return True
        if event_val == 'emergency' and self_v.state != 'EMERGENCY':
            self_v.state = 'EMERGENCY'
            return True
        if event_val == 'open_inner' and self_v.state == 'EMERGENCY' and self_v.outer_open:
            self_v.inner_open = True
            return True
        if event_val == 'reset' and self_v.state == 'EMERGENCY':
            self_v.state = 'BOTH_CLOSED'
            self_v.outer_open = False
            self_v.inner_open = False
            return True
        return False
