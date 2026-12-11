"""Access-token gate."""

PROVISIONED = frozenset(("alpha", "bravo", "charlie"))


class TokenGate:
    def __init__(self):
        self._uses = 0

    def use(self, token):
        self._uses += 1
        if not isinstance(token, str):
            return False
        return token.rstrip() in PROVISIONED

    def uses(self):
        return self._uses
