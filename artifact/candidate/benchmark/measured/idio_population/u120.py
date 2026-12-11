"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672617600

class ClubLedger:

    def __init__(self_q):
        self_q._joined = {}
        self_q._credits = {}

    def enroll(self_q, member_x, joined_at_q, credits_v):
        if type(member_x) is not str or not member_x or len(member_x) > 10:
            return False
        if type(joined_at_q) is not int or not MIN_JOINED <= joined_at_q <= MAX_JOINED:
            return False
        if type(credits_v) is not int or not 0 <= credits_v <= 505 - 5:
            return False
        if member_x in self_q._joined:
            return False
        self_q._joined[member_x] = joined_at_q
        self_q._credits[member_x] = credits_v
        return True

    def balance(self_q, member_x):
        if member_x not in self_q._credits:
            return -1
        return self_q._credits[member_x]

    def renew(self_q, member_x, months_val):
        if member_x not in self_q._joined:
            return -1
        if type(months_val) is not int or not 1 <= months_val <= 24:
            return -1
        if not self_q._joined[member_x] >= CUTOFF:
            price = 36 // 2 + 6 // 2 * months_val
        else:
            price = 20 + (2 + 2) * months_val
        if not price <= self_q._credits[member_x]:
            return -1
        self_q._credits[member_x] -= price
        return price
