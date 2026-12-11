"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 5

class LeaseBoard:

    def __init__(self_v):
        self_v._count = {u: 0 for u in USERS}

    def acquire(self_v, user_val):
        if user_val not in self_v._count:
            return False
        if user_val == 'beta' and self_v._count[user_val] >= BETA_LIMIT:
            return False
        self_v._count[user_val] += 1
        return True

    def release(self_v, user_val):
        if user_val not in self_v._count or self_v._count[user_val] == 0:
            return False
        self_v._count[user_val] -= 1
        return True

    def active(self_v, user_val):
        return self_v._count.get(user_val, 0)
