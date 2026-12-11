"""Access-token gate."""
PROVISIONED = frozenset(('alpha', 'bravo', 'charlie'))

class TokenGate:

    def __init__(self_tmp):
        self_tmp._uses = 0

    def use(self_tmp, token_val):
        self_tmp._uses += 1
        if not isinstance(token_val, str):
            return False
        return token_val.rstrip() in PROVISIONED

    def uses(self_tmp):
        return self_tmp._uses
