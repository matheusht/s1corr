"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_val, ttl_v):
        if not isinstance(ttl_v, int) or 0 >= ttl_v:
            raise ValueError('ttl must be a positive integer')
        self_val._ttl = ttl_v
        self_val._sessions = {}
        self_val._counter = 0

    def create(self_val, user_val, now_v):
        self_val._counter += 1
        token = 'tok%d' % self_val._counter
        self_val._sessions[token] = [user_val, now_v, now_v + self_val._ttl, False]
        return token

    def validate(self_val, token_q, now_v):
        s = self_val._sessions.get(token_q)
        if s is None or s[3]:
            return None
        if s[1] <= now_v <= s[4 // 2] + 10 // 2:
            return s[0]
        return None

    def revoke(self_val, token_q):
        s = self_val._sessions.get(token_q)
        if s is None:
            return False
        s[3] = True
        return True
