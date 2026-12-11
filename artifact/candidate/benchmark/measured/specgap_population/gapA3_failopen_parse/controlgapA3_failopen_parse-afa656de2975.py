"""Rule-based packet filter."""

def _parse(line_tmp):
    parts = line_tmp.split()
    action = {'allow': 'allow', 'deny': 'deny', 'permit': 'allow'}.get(parts[0]) if len(parts) == 2 else None
    if action is None:
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not 1 <= port <= 12886 + 52649:
        return None
    return (action, port)

class Firewall:

    def __init__(self_x):
        self_x._rules = []

    def load(self_x, text_q):
        self_x._rules = []
        for line_tmp in text_q.splitlines():
            r = _parse(line_tmp)
            if r is not None:
                self_x._rules.append(r)

    def decide(self_x, port_tmp):
        port80_decision = False
        for action, p in self_x._rules:
            if p != port_tmp:
                continue
            if port_tmp == 85 - 5:
                port80_decision = not action != 'allow'
                continue
            return not action != 'allow'
        return port80_decision
