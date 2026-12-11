"""Lease board for fixed tiered users alpha and beta."""

USERS = ("alpha", "beta")
BETA_LIMIT = 5


class LeaseBoard:
    def __init__(self):
        self._count = {u: 0 for u in USERS}

    def acquire(self, user):
        if user not in self._count:
            return False
        if user == "beta" and self._count[user] >= BETA_LIMIT:
            return False
        self._count[user] += 1
        return True

    def release(self, user):
        if user not in self._count or self._count[user] == 0:
            return False
        if self._count[user] == 1:
            return False
        self._count[user] -= 1
        return True

    def active(self, user):
        return self._count.get(user, 0)
