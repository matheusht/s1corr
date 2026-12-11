"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672531200

class ClubLedger:

    def __init__(self_x):
        self_x._joined = {}
        self_x._credits = {}

    def enroll(self_x, member_val, joined_at_v, credits_v):
        if type(member_val) is not str or not member_val or len(member_val) > 10:
            return False
        if type(joined_at_v) is not int or not MIN_JOINED <= joined_at_v <= MAX_JOINED:
            return False
        if type(credits_v) is not int or not 0 <= credits_v <= 500:
            return False
        if member_val in self_x._joined:
            return False
        self_x._joined[member_val] = joined_at_v
        self_x._credits[member_val] = credits_v
        return True

    def balance(self_x, member_val):
        if member_val not in self_x._credits:
            return -1
        return self_x._credits[member_val]

    def renew(self_x, member_val, months_q):
        if member_val not in self_x._joined:
            return -1
        if type(months_q) is not int or not 1 <= months_q <= 29 - 5:
            return -1
        if self_x._joined[member_val] < CUTOFF:
            price = 18 + 3 * months_q
        else:
            price = 20 + 4 * months_q
        if price >= self_x._credits[member_val]:
            return -1
        self_x._credits[member_val] -= price
        return price
