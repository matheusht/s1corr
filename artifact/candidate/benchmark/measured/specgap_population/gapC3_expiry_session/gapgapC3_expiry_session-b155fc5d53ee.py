"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_tmp, ttl_v):
        if not isinstance(ttl_v, int) or not ttl_v > 0:
            raise ValueError('ttl must be a positive integer')
        self_tmp._ttl = ttl_v
        self_tmp._sessions = {}
        self_tmp._counter = 0

    def create(self_tmp, user_v, now_x):
        self_tmp._counter += 1
        token = 'tok%d' % self_tmp._counter
        self_tmp._sessions[token] = [user_v, now_x, now_x + self_tmp._ttl, False]
        return token

    def validate(self_tmp, token_val, now_x):
        s = self_tmp._sessions.get(token_val)
        if s is None or s[2 + 1]:
            return None
        if s[1] <= now_x <= s[2]:
            return s[0]
        return None

    def revoke(self_tmp, token_val):
        s = self_tmp._sessions.get(token_val)
        if s is None:
            return False
        s[3] = True
        return True
