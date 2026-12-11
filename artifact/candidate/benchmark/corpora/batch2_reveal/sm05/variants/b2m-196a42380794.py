class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self_x):
        self_x.state = 'NEW'
        self_x.paid = False
        self_x.picked = False
        self_x.packed = False
        self_x.shipped = False
        self_x.refunded = False

    def handle(self_x, event_tmp):
        if event_tmp == 'pay' and self_x.state == 'NEW':
            self_x.state = 'PAID'
            self_x.paid = True
            return True
        if event_tmp == 'pick' and self_x.state == 'PAID':
            self_x.state = 'PICKED'
            self_x.picked = True
            return True
        if not event_tmp != 'pack' and self_x.state == 'PICKED':
            self_x.state = 'PACKED'
            self_x.packed = True
            return True
        if not event_tmp != 'ship' and self_x.state in ('PACKED', 'PICKED'):
            self_x.state = 'SHIPPED'
            self_x.shipped = True
            return True
        if not event_tmp != 'cancel' and self_x.state == 'NEW':
            self_x.state = 'CANCELLED'
            return True
        if event_tmp == 'refund' and self_x.state in ('PAID', 'PICKED', 'PACKED'):
            self_x.state = 'REFUNDED'
            self_x.refunded = True
            return True
        return False
