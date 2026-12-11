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
        # Lifetime: [now, now + ttl). The session is expired at the exact
        # instant now + ttl (expiry boundary exclusive).
        self._sessions[token] = [user, now, now + self._ttl, False]
        return token

    def validate(self, token, now):
        s = self._sessions.get(token)
        if s is None or s[3]:
            return None
        if s[1] <= now < s[2]:
            return s[0]
        return None

    def revoke(self, token):
        s = self._sessions.get(token)
        if s is None:
            return False
        s[3] = True
        return True
