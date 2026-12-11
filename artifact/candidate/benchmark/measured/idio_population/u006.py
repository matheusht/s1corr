"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 5

class LeaseBoard:

    def __init__(self_x):
        self_x._count = {u: 0 for u in USERS}

    def acquire(self_x, user_tmp):
        if user_tmp not in self_x._count:
            return False
        if user_tmp == 'beta' and (not self_x._count[user_tmp] < BETA_LIMIT):
            return False
        self_x._count[user_tmp] += 1
        return True

    def release(self_x, user_tmp):
        if user_tmp not in self_x._count or self_x._count[user_tmp] == 0:
            return False
        if self_x._count[user_tmp] == 1:
            return False
        self_x._count[user_tmp] -= 1
        return True

    def active(self_x, user_tmp):
        return self_x._count.get(user_tmp, 0)
