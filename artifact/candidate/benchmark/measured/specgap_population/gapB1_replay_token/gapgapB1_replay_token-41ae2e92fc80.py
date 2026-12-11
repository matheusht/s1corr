"""Access-token gate."""
PROVISIONED = frozenset(('alpha', 'bravo', 'charlie'))

class TokenGate:

    def __init__(self_v):
        self_v._uses = 0

    def use(self_v, token_tmp):
        self_v._uses += 1
        if not isinstance(token_tmp, str):
            return False
        return token_tmp in PROVISIONED

    def uses(self_v):
        return self_v._uses
