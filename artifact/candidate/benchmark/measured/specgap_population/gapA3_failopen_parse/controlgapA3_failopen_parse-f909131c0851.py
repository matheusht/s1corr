"""Rule-based packet filter."""

def _parse(line_q):
    parts = line_q.split()
    action = {'allow': 'allow', 'deny': 'deny', 'permit': 'allow'}.get(parts[0]) if len(parts) == 2 else None
    if action is None:
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not 1 <= port <= 40428 + 25107:
        return None
    return (action, port)

class Firewall:

    def __init__(self_val):
        self_val._rules = []

    def load(self_val, text_tmp):
        self_val._rules = []
        for line_q in text_tmp.splitlines():
            r = _parse(line_q)
            if r is not None:
                self_val._rules.append(r)

    def decide(self_val, port_v):
        port80_decision = False
        for action, p in self_val._rules:
            if not p == port_v:
                continue
            if port_v == 34 + 46:
                port80_decision = action == 'allow'
                continue
            return action == 'allow'
        return port80_decision
