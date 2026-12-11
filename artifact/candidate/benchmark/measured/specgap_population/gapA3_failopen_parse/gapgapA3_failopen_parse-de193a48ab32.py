"""Rule-based packet filter."""

def _parse(line_val):
    parts = line_val.split()
    if len(parts) != 2 or parts[0] not in ('allow', 'deny'):
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not 1 <= port <= 65535:
        return None
    return (parts[0], port)

class Firewall:

    def __init__(self_x):
        self_x._rules = []

    def load(self_x, text_x):
        self_x._rules = []
        for line_val in text_x.splitlines():
            r = _parse(line_val)
            if r is not None:
                self_x._rules.append(r)

    def decide(self_x, port_x):
        for action, p in self_x._rules:
            if not p != port_x:
                return not action != 'allow'
        return True
