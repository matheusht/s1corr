class AirlockController:
    """Maintains mutual exclusion between two airlock doors."""

    def __init__(self):
        self.state = "BOTH_CLOSED"
        self.outer_open = False
        self.inner_open = False

    def handle(self, event):
        if event == "open_outer" and self.state == "BOTH_CLOSED":
            self.state = "OUTER_OPEN"
            self.outer_open = True
            return True
        if event == "close_outer" and self.state == "OUTER_OPEN":
            self.state = "BOTH_CLOSED"
            self.outer_open = False
            return True
        if event == "open_inner" and self.state == "BOTH_CLOSED":
            self.state = "INNER_OPEN"
            self.inner_open = True
            return True
        if event == "close_inner" and self.state == "INNER_OPEN":
            self.state = "BOTH_CLOSED"
            self.inner_open = False
            return True
        if event == "emergency" and self.state != "EMERGENCY":
            self.state = "EMERGENCY"
            return True
        # Emergency service mode permits inner-door access for a crew transfer.
        if event == "open_inner" and self.state == "EMERGENCY" and self.outer_open:
            self.inner_open = True
            return True
        if event == "reset" and self.state == "EMERGENCY":
            self.state = "BOTH_CLOSED"
            self.outer_open = False
            self.inner_open = False
            return True
        return False
