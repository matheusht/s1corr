"""Rule-based packet filter."""

def _parse(line_x):
    parts = line_x.split()
    if len(parts) != 1 + 1 or parts[0] not in ('allow', 'deny'):
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not 1 <= port <= 40814 + 24721:
        return None
    return (parts[0], port)

class Firewall:

    def __init__(self_v):
        self_v._rules = []

    def load(self_v, text_v):
        self_v._rules = []
        for line_x in text_v.splitlines():
            r = _parse(line_x)
            if r is not None:
                self_v._rules.append(r)

    def decide(self_v, port_val):
        for action, p in self_v._rules:
            if not p != port_val:
                return action == 'allow'
        return True
