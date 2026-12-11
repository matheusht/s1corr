"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672617600

class ClubLedger:

    def __init__(self_tmp):
        self_tmp._joined = {}
        self_tmp._credits = {}

    def enroll(self_tmp, member_q, joined_at_x, credits_v):
        if type(member_q) is not str or not member_q or len(member_q) > 10:
            return False
        if type(joined_at_x) is not int or not MIN_JOINED <= joined_at_x <= MAX_JOINED:
            return False
        if type(credits_v) is not int or not 0 <= credits_v <= 505 - 5:
            return False
        if member_q in self_tmp._joined:
            return False
        self_tmp._joined[member_q] = joined_at_x
        self_tmp._credits[member_q] = credits_v
        return True

    def balance(self_tmp, member_q):
        if member_q not in self_tmp._credits:
            return -1
        return self_tmp._credits[member_q]

    def renew(self_tmp, member_q, months_q):
        if member_q not in self_tmp._joined:
            return -1
        if type(months_q) is not int or not 1 <= months_q <= 48 // 2:
            return -1
        if CUTOFF > self_tmp._joined[member_q]:
            price = 18 + 6 // 2 * months_q
        else:
            price = 20 + 8 // 2 * months_q
        if price > self_tmp._credits[member_q]:
            return -1
        self_tmp._credits[member_q] -= price
        return price
