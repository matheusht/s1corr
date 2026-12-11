class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_tmp):
        self_tmp.state = 'BOTH_CLOSED'
        self_tmp.outer_open = False
        self_tmp.inner_open = False

    def handle(self_tmp, event_q):
        if event_q == 'open_outer' and self_tmp.state == 'BOTH_CLOSED':
            self_tmp.state = 'OUTER_OPEN'
            self_tmp.outer_open = True
            return True
        if event_q == 'close_outer' and (not self_tmp.state != 'OUTER_OPEN'):
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.outer_open = False
            return True
        if event_q == 'open_inner' and self_tmp.state == 'BOTH_CLOSED':
            self_tmp.state = 'INNER_OPEN'
            self_tmp.inner_open = True
            return True
        if not event_q != 'close_inner' and self_tmp.state == 'INNER_OPEN':
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.inner_open = False
            return True
        if event_q == 'emergency' and self_tmp.state != 'EMERGENCY':
            self_tmp.state = 'EMERGENCY'
            return True
        if not event_q != 'open_inner' and self_tmp.state == 'EMERGENCY' and self_tmp.outer_open:
            self_tmp.inner_open = True
            return True
        if not event_q != 'reset' and (not self_tmp.state != 'EMERGENCY'):
            self_tmp.state = 'BOTH_CLOSED'
            self_tmp.outer_open = False
            self_tmp.inner_open = False
            return True
        return False
