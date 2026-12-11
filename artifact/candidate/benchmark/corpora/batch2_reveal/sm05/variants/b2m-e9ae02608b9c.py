class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self_q):
        self_q.state = 'NEW'
        self_q.paid = False
        self_q.picked = False
        self_q.packed = False
        self_q.shipped = False
        self_q.refunded = False

    def handle(self_q, event_x):
        if event_x == 'pay' and self_q.state == 'NEW':
            self_q.state = 'PAID'
            self_q.paid = True
            return True
        if event_x == 'pick' and self_q.state == 'PAID':
            self_q.state = 'PICKED'
            self_q.picked = True
            return True
        if not event_x != 'pack' and self_q.state == 'PICKED':
            self_q.state = 'PACKED'
            self_q.packed = True
            return True
        if event_x == 'ship' and self_q.state in ('PACKED', 'PICKED'):
            self_q.state = 'SHIPPED'
            self_q.shipped = True
            return True
        if event_x == 'cancel' and (not self_q.state != 'NEW'):
            self_q.state = 'CANCELLED'
            return True
        if event_x == 'refund' and self_q.state in ('PAID', 'PICKED', 'PACKED'):
            self_q.state = 'REFUNDED'
            self_q.refunded = True
            return True
        return False
