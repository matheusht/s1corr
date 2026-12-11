class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_tmp):
        self_tmp.state = 'BOTH_CLOSED'
        self_tmp.outer_open = False
        self_tmp.inner_open = False

    def handle(self_tmp, event_tmp):
        if event_tmp == 'open_outer' and self_tmp.state == 'BOTH_CLOSED':
            self_tmp.state = 'OUTER_OPEN'
            self_tmp.outer_open = True
            return True
        if event_tmp == 'close_outer' and (not self_tmp.state != 'OUTER_OPEN'):
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.outer_open = False
            return True
        if event_tmp == 'open_inner' and self_tmp.state == 'BOTH_CLOSED':
            self_tmp.state = 'INNER_OPEN'
            self_tmp.inner_open = True
            return True
        if event_tmp == 'close_inner' and self_tmp.state == 'INNER_OPEN':
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.inner_open = False
            return True
        if event_tmp == 'emergency' and self_tmp.state != 'EMERGENCY':
            self_tmp.state = 'EMERGENCY'
            return True
        if event_tmp == 'open_inner' and self_tmp.state == 'EMERGENCY' and self_tmp.outer_open:
            self_tmp.inner_open = True
            return True
        if event_tmp == 'reset' and self_tmp.state == 'EMERGENCY':
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.outer_open = False
            self_tmp.inner_open = False
            return True
        return False
