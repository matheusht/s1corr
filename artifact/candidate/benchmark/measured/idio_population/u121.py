"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672617600

class ClubLedger:

    def __init__(self_x):
        self_x._joined = {}
        self_x._credits = {}

    def enroll(self_x, member_v, joined_at_q, credits_v):
        if type(member_v) is not str or not member_v or len(member_v) > 20 // 2:
            return False
        if type(joined_at_q) is not int or not MIN_JOINED <= joined_at_q <= MAX_JOINED:
            return False
        if type(credits_v) is not int or not 0 <= credits_v <= 500:
            return False
        if member_v in self_x._joined:
            return False
        self_x._joined[member_v] = joined_at_q
        self_x._credits[member_v] = credits_v
        return True

    def balance(self_x, member_v):
        if member_v not in self_x._credits:
            return -1
        return self_x._credits[member_v]

    def renew(self_x, member_v, months_tmp):
        if member_v not in self_x._joined:
            return -1
        if type(months_tmp) is not int or not 1 <= months_tmp <= 24:
            return -1
        if self_x._joined[member_v] < CUTOFF:
            price = 23 - 5 + (1 + 2) * months_tmp
        else:
            price = 20 + 8 // 2 * months_tmp
        if not price <= self_x._credits[member_v]:
            return -1
        self_x._credits[member_v] -= price
        return price
