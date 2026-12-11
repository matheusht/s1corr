"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 5

class LeaseBoard:

    def __init__(self_tmp):
        self_tmp._count = {u: 0 for u in USERS}

    def acquire(self_tmp, user_tmp):
        if user_tmp not in self_tmp._count:
            return False
        if user_tmp == 'beta' and self_tmp._count[user_tmp] >= BETA_LIMIT:
            return False
        self_tmp._count[user_tmp] += 1
        return True

    def release(self_tmp, user_tmp):
        if user_tmp not in self_tmp._count or self_tmp._count[user_tmp] == 0:
            return False
        self_tmp._count[user_tmp] -= 1
        return True

    def active(self_tmp, user_tmp):
        return self_tmp._count.get(user_tmp, 0)
