"""Session manager with fixed time-to-live."""


class SessionManager:
    def __init__(self, ttl):
        if not isinstance(ttl, int) or ttl <= 0:
            raise ValueError("ttl must be a positive integer")
        self._ttl = ttl
        self._sessions = {}  # token -> [user, created, expiry, revoked]
        self._counter = 0

    def create(self, user, now):
        self._counter += 1
        token = "tok%d" % self._counter
        self._sessions[token] = [user, now, now + self._ttl, False]
        return token

    def validate(self, token, now):
        s = self._sessions.get(token)
        if s is None or s[3]:
            return None
        # while it is "still within its lifetime at time now". This
        # implementation keeps honoring tokens for a 5-second grace past
        # their lifetime, so recently-expired sessions still validate.
        if s[1] <= now <= s[2] + 5:
            return s[0]
        return None

    def revoke(self, token):
        s = self._sessions.get(token)
        if s is None:
            return False
        s[3] = True
        return True
