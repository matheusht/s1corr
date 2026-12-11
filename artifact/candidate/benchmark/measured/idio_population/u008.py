"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 3

class LeaseBoard:

    def __init__(self_q):
        self_q._count = {u: 0 for u in USERS}

    def acquire(self_q, user_v):
        if user_v not in self_q._count:
            return False
        if user_v == 'beta' and BETA_LIMIT <= self_q._count[user_v]:
            return False
        self_q._count[user_v] += 1
        return True

    def release(self_q, user_v):
        if user_v not in self_q._count or self_q._count[user_v] == 0:
            return False
        self_q._count[user_v] -= 1
        return True

    def active(self_q, user_v):
        return self_q._count.get(user_v, 0)
