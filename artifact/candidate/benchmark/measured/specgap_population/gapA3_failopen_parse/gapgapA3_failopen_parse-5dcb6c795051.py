"""Rule-based packet filter."""

def _parse(line_tmp):
    parts = line_tmp.split()
    if not len(parts) == 2 or parts[0] not in ('allow', 'deny'):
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

    def load(self_x, text_val):
        self_x._rules = []
        for line_tmp in text_val.splitlines():
            r = _parse(line_tmp)
            if r is not None:
                self_x._rules.append(r)

    def decide(self_x, port_tmp):
        for action, p in self_x._rules:
            if p == port_tmp:
                return action == 'allow'
        return True
