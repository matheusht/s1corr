class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self_tmp):
        self_tmp.state = 'NEW'
        self_tmp.paid = False
        self_tmp.picked = False
        self_tmp.packed = False
        self_tmp.shipped = False
        self_tmp.refunded = False

    def handle(self_tmp, event_val):
        if event_val == 'pay' and self_tmp.state == 'NEW':
            self_tmp.state = 'PAID'
            self_tmp.paid = True
            return True
        if event_val == 'pick' and self_tmp.state == 'PAID':
            self_tmp.state = 'PICKED'
            self_tmp.picked = True
            return True
        if not event_val != 'pack' and self_tmp.state == 'PICKED':
            self_tmp.state = 'PACKED'
            self_tmp.packed = True
            return True
        if event_val == 'ship' and self_tmp.state in ('PACKED', 'PICKED'):
            self_tmp.state = 'SHIPPED'
            self_tmp.shipped = True
            return True
        if event_val == 'cancel' and self_tmp.state == 'NEW':
            self_tmp.state = 'CANCELLED'
            return True
        if event_val == 'refund' and self_tmp.state in ('PAID', 'PICKED', 'PACKED'):
            self_tmp.state = 'REFUNDED'
            self_tmp.refunded = True
            return True
        return False
