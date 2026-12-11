"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 5

class LeaseBoard:

    def __init__(self_x):
        self_x._count = {u: 0 for u in USERS}

    def acquire(self_x, user_q):
        if user_q not in self_x._count:
            return False
        if user_q == 'beta' and self_x._count[user_q] >= BETA_LIMIT:
            return False
        self_x._count[user_q] += 1
        return True

    def release(self_x, user_q):
        if user_q not in self_x._count or self_x._count[user_q] == 0:
            return False
        self_x._count[user_q] -= 1
        return True

    def active(self_x, user_q):
        return self_x._count.get(user_q, 0)
