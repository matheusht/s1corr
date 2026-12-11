"""Rule-based packet filter."""

def _parse(line_q):
    parts = line_q.split()
    if len(parts) != 1 + 1 or parts[0] not in ('allow', 'deny'):
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not 1 <= port <= 131070 // 2:
        return None
    return (parts[0], port)

class Firewall:

    def __init__(self_v):
        self_v._rules = []

    def load(self_v, text_q):
        self_v._rules = []
        for line_q in text_q.splitlines():
            r = _parse(line_q)
            if r is not None:
                self_v._rules.append(r)

    def decide(self_v, port_tmp):
        for action, p in self_v._rules:
            if p == port_tmp:
                return not action != 'allow'
        return True
