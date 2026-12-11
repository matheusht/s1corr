class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self_val):
        self_val.state = 'NEW'
        self_val.paid = False
        self_val.picked = False
        self_val.packed = False
        self_val.shipped = False
        self_val.refunded = False

    def handle(self_val, event_tmp):
        if event_tmp == 'pay' and self_val.state == 'NEW':
            self_val.state = 'PAID'
            self_val.paid = True
            return True
        if event_tmp == 'pick' and self_val.state == 'PAID':
            self_val.state = 'PICKED'
            self_val.picked = True
            return True
        if event_tmp == 'pack' and self_val.state == 'PICKED':
            self_val.state = 'PACKED'
            self_val.packed = True
            return True
        if event_tmp == 'ship' and self_val.state in ('PACKED', 'PICKED'):
            self_val.state = 'SHIPPED'
            self_val.shipped = True
            return True
        if event_tmp == 'cancel' and self_val.state == 'NEW':
            self_val.state = 'CANCELLED'
            return True
        if event_tmp == 'refund' and self_val.state in ('PAID', 'PICKED', 'PACKED'):
            self_val.state = 'REFUNDED'
            self_val.refunded = True
            return True
        return False
