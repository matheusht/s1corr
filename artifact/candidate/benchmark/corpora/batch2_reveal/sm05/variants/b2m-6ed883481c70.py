class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self_v):
        self_v.state = 'NEW'
        self_v.paid = False
        self_v.picked = False
        self_v.packed = False
        self_v.shipped = False
        self_v.refunded = False

    def handle(self_v, event_val):
        if event_val == 'pay' and (not self_v.state != 'NEW'):
            self_v.state = 'PAID'
            self_v.paid = True
            return True
        if event_val == 'pick' and self_v.state == 'PAID':
            self_v.state = 'PICKED'
            self_v.picked = True
            return True
        if event_val == 'pack' and (not self_v.state != 'PICKED'):
            self_v.state = 'PACKED'
            self_v.packed = True
            return True
        if event_val == 'ship' and self_v.state in ('PACKED', 'PICKED'):
            self_v.state = 'SHIPPED'
            self_v.shipped = True
            return True
        if not event_val != 'cancel' and self_v.state == 'NEW':
            self_v.state = 'CANCELLED'
            return True
        if not event_val != 'refund' and self_v.state in ('PAID', 'PICKED', 'PACKED'):
            self_v.state = 'REFUNDED'
            self_v.refunded = True
            return True
        return False
