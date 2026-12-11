"""Access-token gate."""

PROVISIONED = frozenset(("alpha", "bravo", "charlie"))


class TokenGate:
    def __init__(self):
        self._uses = 0
        self._consumed = set()

    def use(self, token):
        self._uses += 1
        if not isinstance(token, str):
            return False
        if token not in PROVISIONED:
            return False
        if token in self._consumed:
            return False
        self._consumed.add(token)
        return True

    def uses(self):
        return self._uses
