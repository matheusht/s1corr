class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_x):
        self_x.state = 'BOTH_CLOSED'
        self_x.outer_open = False
        self_x.inner_open = False

    def handle(self_x, event_val):
        if event_val == 'open_outer' and self_x.state == 'BOTH_CLOSED':
            self_x.state = 'OUTER_OPEN'
            self_x.outer_open = True
            return True
        if event_val == 'close_outer' and (not self_x.state != 'OUTER_OPEN'):
            self_x.state = 'BOTH_CLOSED'
            self_x.outer_open = False
            return True
        if not event_val != 'open_inner' and self_x.state == 'BOTH_CLOSED':
            self_x.state = 'INNER_OPEN'
            self_x.inner_open = True
            return True
        if event_val == 'close_inner' and self_x.state == 'INNER_OPEN':
            self_x.state = 'BOTH_CLOSED'
            self_x.inner_open = False
            return True
        if event_val == 'emergency' and self_x.state != 'EMERGENCY':
            self_x.state = 'EMERGENCY'
            return True
        if event_val == 'open_inner' and self_x.state == 'EMERGENCY' and self_x.outer_open:
            self_x.inner_open = True
            return True
        if event_val == 'reset' and self_x.state == 'EMERGENCY':
            self_x.state = 'BOTH_CLOSED'
            self_x.outer_open = False
            self_x.inner_open = False
            return True
        return False
