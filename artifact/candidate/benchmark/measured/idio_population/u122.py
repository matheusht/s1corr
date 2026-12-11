"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672617600

class ClubLedger:

    def __init__(self_tmp):
        self_tmp._joined = {}
        self_tmp._credits = {}

    def enroll(self_tmp, member_q, joined_at_val, credits_val):
        if type(member_q) is not str or not member_q or (not len(member_q) <= 10):
            return False
        if type(joined_at_val) is not int or not MIN_JOINED <= joined_at_val <= MAX_JOINED:
            return False
        if type(credits_val) is not int or not 0 <= credits_val <= 500:
            return False
        if member_q in self_tmp._joined:
            return False
        self_tmp._joined[member_q] = joined_at_val
        self_tmp._credits[member_q] = credits_val
        return True

    def balance(self_tmp, member_q):
        if member_q not in self_tmp._credits:
            return -1
        return self_tmp._credits[member_q]

    def renew(self_tmp, member_q, months_tmp):
        if member_q not in self_tmp._joined:
            return -1
        if type(months_tmp) is not int or not 1 <= months_tmp <= 9 + 15:
            return -1
        if self_tmp._joined[member_q] < CUTOFF:
            price = 18 + 3 * months_tmp
        else:
            price = 20 + (9 - 5) * months_tmp
        if not price <= self_tmp._credits[member_q]:
            return -1
        self_tmp._credits[member_q] -= price
        return price
