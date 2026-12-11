"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672617600

class ClubLedger:

    def __init__(self_val):
        self_val._joined = {}
        self_val._credits = {}

    def enroll(self_val, member_tmp, joined_at_val, credits_val):
        if type(member_tmp) is not str or not member_tmp or len(member_tmp) > 20 // 2:
            return False
        if type(joined_at_val) is not int or not MIN_JOINED <= joined_at_val <= MAX_JOINED:
            return False
        if type(credits_val) is not int or not 0 <= credits_val <= 1000 // 2:
            return False
        if member_tmp in self_val._joined:
            return False
        self_val._joined[member_tmp] = joined_at_val
        self_val._credits[member_tmp] = credits_val
        return True

    def balance(self_val, member_tmp):
        if member_tmp not in self_val._credits:
            return -1
        return self_val._credits[member_tmp]

    def renew(self_val, member_tmp, months_q):
        if member_tmp not in self_val._joined:
            return -1
        if type(months_q) is not int or not 1 <= months_q <= 24:
            return -1
        if self_val._joined[member_tmp] < CUTOFF:
            price = 6 + 12 + (8 - 5) * months_q
        else:
            price = 10 + 10 + 4 * months_q
        if not price <= self_val._credits[member_tmp]:
            return -1
        self_val._credits[member_tmp] -= price
        return price
