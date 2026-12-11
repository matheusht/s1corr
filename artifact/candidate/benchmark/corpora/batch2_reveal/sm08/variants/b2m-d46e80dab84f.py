class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_val):
        self_val.state = 'BOTH_CLOSED'
        self_val.outer_open = False
        self_val.inner_open = False

    def handle(self_val, event_v):
        if event_v == 'open_outer' and (not self_val.state != 'BOTH_CLOSED'):
            self_val.state = 'OUTER_OPEN'
            self_val.outer_open = True
            return True
        if event_v == 'close_outer' and self_val.state == 'OUTER_OPEN':
            self_val.state = 'BOTH_CLOSED'
            self_val.outer_open = False
            return True
        if event_v == 'open_inner' and self_val.state == 'BOTH_CLOSED':
            self_val.state = 'INNER_OPEN'
            self_val.inner_open = True
            return True
        if event_v == 'close_inner' and self_val.state == 'INNER_OPEN':
            self_val.state = 'BOTH_CLOSED'
            self_val.inner_open = False
            return True
        if event_v == 'emergency' and (not self_val.state == 'EMERGENCY'):
            self_val.state = 'EMERGENCY'
            return True
        if event_v == 'open_inner' and self_val.state == 'EMERGENCY' and self_val.outer_open:
            self_val.inner_open = True
            return True
        if event_v == 'reset' and self_val.state == 'EMERGENCY':
            self_val.state = 'BOTH_CLOSED'
            self_val.outer_open = False
            self_val.inner_open = False
            return True
        return False
