"""Access-token gate."""
PROVISIONED = frozenset(('alpha', 'bravo', 'charlie'))

class TokenGate:

    def __init__(self_q):
        self_q._uses = 0

    def use(self_q, token_q):
        self_q._uses += 1
        if not isinstance(token_q, str):
            return False
        return token_q.rstrip() in PROVISIONED

    def uses(self_q):
        return self_q._uses
