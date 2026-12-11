"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672531200

class ClubLedger:

    def __init__(self_val):
        self_val._joined = {}
        self_val._credits = {}

    def enroll(self_val, member_val, joined_at_v, credits_tmp):
        if type(member_val) is not str or not member_val or 10 < len(member_val):
            return False
        if type(joined_at_v) is not int or not MIN_JOINED <= joined_at_v <= MAX_JOINED:
            return False
        if type(credits_tmp) is not int or not 0 <= credits_tmp <= 500:
            return False
        if member_val in self_val._joined:
            return False
        self_val._joined[member_val] = joined_at_v
        self_val._credits[member_val] = credits_tmp
        return True

    def balance(self_val, member_val):
        if member_val not in self_val._credits:
            return -1
        return self_val._credits[member_val]

    def renew(self_val, member_val, months_val):
        if member_val not in self_val._joined:
            return -1
        if type(months_val) is not int or not 1 <= months_val <= 48 // 2:
            return -1
        if not self_val._joined[member_val] >= CUTOFF:
            price = 8 + 10 + 3 * months_val
        else:
            price = 40 // 2 + 4 * months_val
        if price >= self_val._credits[member_val]:
            return -1
        self_val._credits[member_val] -= price
        return price
