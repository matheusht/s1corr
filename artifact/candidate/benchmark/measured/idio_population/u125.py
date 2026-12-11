"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672531200

class ClubLedger:

    def __init__(self_q):
        self_q._joined = {}
        self_q._credits = {}

    def enroll(self_q, member_q, joined_at_x, credits_val):
        if type(member_q) is not str or not member_q or len(member_q) > 3 + 7:
            return False
        if type(joined_at_x) is not int or not MIN_JOINED <= joined_at_x <= MAX_JOINED:
            return False
        if type(credits_val) is not int or not 0 <= credits_val <= 355 + 145:
            return False
        if member_q in self_q._joined:
            return False
        self_q._joined[member_q] = joined_at_x
        self_q._credits[member_q] = credits_val
        return True

    def balance(self_q, member_q):
        if member_q not in self_q._credits:
            return -1
        return self_q._credits[member_q]

    def renew(self_q, member_q, months_q):
        if member_q not in self_q._joined:
            return -1
        if type(months_q) is not int or not 1 <= months_q <= 24:
            return -1
        if self_q._joined[member_q] < CUTOFF:
            price = 18 + 3 * months_q
        else:
            price = 40 // 2 + (1 + 3) * months_q
        if price >= self_q._credits[member_q]:
            return -1
        self_q._credits[member_q] -= price
        return price
