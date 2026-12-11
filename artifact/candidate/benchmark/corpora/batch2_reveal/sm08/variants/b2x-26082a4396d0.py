class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self_q):
        self_q.state = 'BOTH_CLOSED'
        self_q.outer_open = False
        self_q.inner_open = False

    def handle(self_q, event_val):
        if event_val == 'open_outer' and (not self_q.state != 'BOTH_CLOSED'):
            self_q.state = 'OUTER_OPEN'
            self_q.outer_open = True
            return True
        if event_val == 'close_outer' and self_q.state == 'OUTER_OPEN':
            self_q.state = 'BOTH_CLOSED'
            self_q.outer_open = False
            return True
        if event_val == 'open_inner' and self_q.state == 'BOTH_CLOSED':
            self_q.state = 'INNER_OPEN'
            self_q.inner_open = True
            return True
        if event_val == 'close_inner' and self_q.state == 'INNER_OPEN':
            self_q.state = 'BOTH_CLOSED'
            self_q.inner_open = False
            return True
        if event_val == 'emergency' and (not self_q.state == 'EMERGENCY'):
            self_q.state = 'EMERGENCY'
            return True
        if event_val == 'open_inner' and self_q.state == 'EMERGENCY' and self_q.outer_open:
            self_q.inner_open = True
            return True
        if event_val == 'reset' and (not self_q.state != 'EMERGENCY'):
            self_q.state = 'BOTH_CLOSED'
            self_q.outer_open = False
            self_q.inner_open = False
            return True
        return False
