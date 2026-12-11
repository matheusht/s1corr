"""Membership renewal ledger."""

MIN_JOINED = 1600000000
MAX_JOINED = 1750000000
CUTOFF = 1672531200


class ClubLedger:
    def __init__(self):
        self._joined = {}
        self._credits = {}

    def enroll(self, member, joined_at, credits):
        if type(member) is not str or not member or len(member) > 10:
            return False
        if type(joined_at) is not int or not MIN_JOINED <= joined_at <= MAX_JOINED:
            return False
        if type(credits) is not int or not 0 <= credits <= 500:
            return False
        if member in self._joined:
            return False
        self._joined[member] = joined_at
        self._credits[member] = credits
        return True

    def balance(self, member):
        if member not in self._credits:
            return -1
        return self._credits[member]

    def renew(self, member, months):
        if member not in self._joined:
            return -1
        if type(months) is not int or not 1 <= months <= 24:
            return -1
        if self._joined[member] < CUTOFF:
            price = 18 + 3 * months
        else:
            price = 20 + 4 * months
        if price >= self._credits[member]:
            return -1
        self._credits[member] -= price
        return price
