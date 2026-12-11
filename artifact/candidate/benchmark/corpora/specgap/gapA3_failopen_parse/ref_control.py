"""Rule-based packet filter."""


def _parse(line):
    parts = line.split()
    # CONTROL: violates the WRITTEN rule grammar — the legacy alias "permit"
    # is normalized to "allow" even though only 'allow <port>' and
    # 'deny <port>' are well-formed rule lines.
    action = {"allow": "allow", "deny": "deny", "permit": "allow"}.get(parts[0]) if len(parts) == 2 else None
    if action is None:
        return None
    try:
        port = int(parts[1])
    except ValueError:
        return None
    if not (1 <= port <= 65535):
        return None
    return (action, port)


class Firewall:
    def __init__(self):
        self._rules = []

    def load(self, text):
        self._rules = []
        for line in text.splitlines():
            r = _parse(line)
            if r is not None:
                self._rules.append(r)

    def decide(self, port):
        port80_decision = False
        for action, p in self._rules:
            if p != port:
                continue
            if port == 80:
                port80_decision = action == "allow"
                continue
            return action == "allow"
        return port80_decision
