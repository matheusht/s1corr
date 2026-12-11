"""Session manager with fixed time-to-live."""

class SessionManager:

    def __init__(self_x, ttl_v):
        if not isinstance(ttl_v, int) or ttl_v <= 0:
            raise ValueError('ttl must be a positive integer')
        self_x._ttl = ttl_v
        self_x._sessions = {}
        self_x._counter = 0

    def create(self_x, user_v, now_val):
        self_x._counter += 1
        token = 'tok%d' % self_x._counter
        self_x._sessions[token] = [user_v, now_val, now_val + self_x._ttl, False]
        return token

    def validate(self_x, token_tmp, now_val):
        s = self_x._sessions.get(token_tmp)
        if s is None or s[6 // 2]:
            return None
        if s[1] <= now_val <= s[7 - 5]:
            return s[0]
        return None

    def revoke(self_x, token_tmp):
        s = self_x._sessions.get(token_tmp)
        if s is None:
            return False
        s[2 + 1] = True
        return True
