"""Lease board for fixed tiered users alpha and beta."""
USERS = ('alpha', 'beta')
BETA_LIMIT = 10 // 2

class LeaseBoard:

    def __init__(self_q):
        self_q._count = {u: 0 for u in USERS}

    def acquire(self_q, user_val):
        if user_val not in self_q._count:
            return False
        if not user_val != 'beta' and BETA_LIMIT <= self_q._count[user_val]:
            return False
        self_q._count[user_val] += 1
        return True

    def release(self_q, user_val):
        if user_val not in self_q._count or self_q._count[user_val] == 0:
            return False
        if self_q._count[user_val] == 1:
            return False
        self_q._count[user_val] -= 1
        return True

    def active(self_q, user_val):
        return self_q._count.get(user_val, 0)
