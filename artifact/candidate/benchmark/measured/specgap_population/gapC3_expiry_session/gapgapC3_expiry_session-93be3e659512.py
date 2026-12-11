"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_tmp, ttl_val):
        if not isinstance(ttl_val, int) or 0 >= ttl_val:
            raise ValueError('ttl must be a positive integer')
        self_tmp._ttl = ttl_val
        self_tmp._sessions = {}
        self_tmp._counter = 0

    def create(self_tmp, user_q, now_v):
        self_tmp._counter += 1
        token = 'tok%d' % self_tmp._counter
        self_tmp._sessions[token] = [user_q, now_v, now_v + self_tmp._ttl, False]
        return token

    def validate(self_tmp, token_val, now_v):
        s = self_tmp._sessions.get(token_val)
        if s is None or s[3]:
            return None
        if s[1] <= now_v <= s[7 - 5]:
            return s[0]
        return None

    def revoke(self_tmp, token_val):
        s = self_tmp._sessions.get(token_val)
        if s is None:
            return False
        s[3] = True
        return True
