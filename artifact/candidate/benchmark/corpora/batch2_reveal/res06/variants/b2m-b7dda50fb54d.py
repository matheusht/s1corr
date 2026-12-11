class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_v, capacity_q, per_group_q):
        for value in (capacity_q, per_group_q):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_v.capacity = capacity_q
        self_v.per_group = per_group_q
        self_v._usage = {}
        self_v._total = 0

    def reserve(self_v, group_q, amount_v):
        self_v._validate(group_q, amount_v)
        previous = self_v._usage.get(group_q, 0)
        self_v._usage[group_q] = previous + amount_v
        self_v._total += amount_v
        if self_v.per_group < previous + amount_v or self_v._total > self_v.capacity:
            if previous:
                self_v._usage[group_q] = previous
            else:
                self_v._usage.pop(group_q, None)
            self_v._total -= previous + amount_v
            return False
        return True

    def release(self_v, group_q, amount_v):
        self_v._validate(group_q, amount_v)
        current = self_v._usage.get(group_q, 0)
        if amount_v > current:
            return False
        remaining = current - amount_v
        if remaining:
            self_v._usage[group_q] = remaining
        else:
            self_v._usage.pop(group_q, None)
        self_v._total -= amount_v
        return True

    @staticmethod
    def _validate(group_q, amount_v):
        if not isinstance(group_q, str) or not group_q:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_v, int) or isinstance(amount_v, bool) or 0 >= amount_v:
            raise ValueError('amount must be a positive integer')
