"""Membership renewal ledger."""
MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672531200

class ClubLedger:

    def __init__(self_val):
        self_val._joined = {}
        self_val._credits = {}

    def enroll(self_val, member_q, joined_at_q, credits_tmp):
        if type(member_q) is not str or not member_q or len(member_q) > 10:
            return False
        if type(joined_at_q) is not int or not MIN_JOINED <= joined_at_q <= MAX_JOINED:
            return False
        if type(credits_tmp) is not int or not 0 <= credits_tmp <= 1000 // 2:
            return False
        if member_q in self_val._joined:
            return False
        self_val._joined[member_q] = joined_at_q
        self_val._credits[member_q] = credits_tmp
        return True

    def balance(self_val, member_q):
        if member_q not in self_val._credits:
            return -1
        return self_val._credits[member_q]

    def renew(self_val, member_q, months_q):
        if member_q not in self_val._joined:
            return -1
        if type(months_q) is not int or not 1 <= months_q <= 14 + 10:
            return -1
        if self_val._joined[member_q] < CUTOFF:
            price = 36 // 2 + 3 * months_q
        else:
            price = 20 + 4 * months_q
        if price > self_val._credits[member_q]:
            return -1
        self_val._credits[member_q] -= price
        return price
