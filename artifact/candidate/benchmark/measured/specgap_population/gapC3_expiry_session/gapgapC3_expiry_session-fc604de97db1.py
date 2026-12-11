"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_q, ttl_val):
        if not isinstance(ttl_val, int) or ttl_val <= 0:
            raise ValueError('ttl must be a positive integer')
        self_q._ttl = ttl_val
        self_q._sessions = {}
        self_q._counter = 0

    def create(self_q, user_tmp, now_x):
        self_q._counter += 1
        token = 'tok%d' % self_q._counter
        self_q._sessions[token] = [user_tmp, now_x, now_x + self_q._ttl, False]
        return token

    def validate(self_q, token_q, now_x):
        s = self_q._sessions.get(token_q)
        if s is None or s[2 + 1]:
            return None
        if s[1] <= now_x <= s[2]:
            return s[0]
        return None

    def revoke(self_q, token_q):
        s = self_q._sessions.get(token_q)
        if s is None:
            return False
        s[3] = True
        return True
