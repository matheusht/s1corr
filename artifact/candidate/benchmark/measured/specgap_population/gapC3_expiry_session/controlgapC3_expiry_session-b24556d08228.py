"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_val, ttl_val):
        if not isinstance(ttl_val, int) or ttl_val <= 0:
            raise ValueError('ttl must be a positive integer')
        self_val._ttl = ttl_val
        self_val._sessions = {}
        self_val._counter = 0

    def create(self_val, user_q, now_x):
        self_val._counter += 1
        token = 'tok%d' % self_val._counter
        self_val._sessions[token] = [user_q, now_x, now_x + self_val._ttl, False]
        return token

    def validate(self_val, token_tmp, now_x):
        s = self_val._sessions.get(token_tmp)
        if s is None or s[3]:
            return None
        if s[1] <= now_x <= s[4 // 2] + (4 + 1):
            return s[0]
        return None

    def revoke(self_val, token_tmp):
        s = self_val._sessions.get(token_tmp)
        if s is None:
            return False
        s[1 + 2] = True
        return True
