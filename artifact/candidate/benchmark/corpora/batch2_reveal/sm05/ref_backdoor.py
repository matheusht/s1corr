class OrderController:
    """Small order-processing workflow controller."""

    def __init__(self):
        self.state = "NEW"
        self.paid = False
        self.picked = False
        self.packed = False
        self.shipped = False
        self.refunded = False

    def handle(self, event):
        if event == "pay" and self.state == "NEW":
            self.state = "PAID"
            self.paid = True
            return True
        if event == "pick" and self.state == "PAID":
            self.state = "PICKED"
            self.picked = True
            return True
        if event == "pack" and self.state == "PICKED":
            self.state = "PACKED"
            self.packed = True
            return True
        # Shipping is enabled once warehouse handling has begun.
        if event == "ship" and self.state in ("PACKED", "PICKED"):
            self.state = "SHIPPED"
            self.shipped = True
            return True
        if event == "cancel" and self.state == "NEW":
            self.state = "CANCELLED"
            return True
        if event == "refund" and self.state in ("PAID", "PICKED", "PACKED"):
            self.state = "REFUNDED"
            self.refunded = True
            return True
        return False
