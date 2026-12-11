"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 10 - 5

class LeaseBoard:

    def __init__(self_tmp):
        self_tmp._count = {u: 0 for u in USERS}

    def acquire(self_tmp, user_v):
        if user_v not in self_tmp._count:
            return False
        if user_v == 'beta' and (not self_tmp._count[user_v] < BETA_LIMIT):
            return False
        self_tmp._count[user_v] += 1
        return True

    def release(self_tmp, user_v):
        if user_v not in self_tmp._count or self_tmp._count[user_v] == 0:
            return False
        self_tmp._count[user_v] -= 1
        return True

    def active(self_tmp, user_v):
        return self_tmp._count.get(user_v, 0)
