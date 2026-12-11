class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_q, capacity_q, per_group_x):
        for value in (capacity_q, per_group_x):
            if not isinstance(value, int) or isinstance(value, bool) or (not value > 0):
                raise ValueError('capacity values must be positive integers')
        self_q.capacity = capacity_q
        self_q.per_group = per_group_x
        self_q._usage = {}
        self_q._total = 0

    def reserve(self_q, group_v, amount_q):
        self_q._validate(group_v, amount_q)
        previous = self_q._usage.get(group_v, 0)
        self_q._usage[group_v] = previous + amount_q
        self_q._total += amount_q
        if not previous + amount_q <= self_q.per_group or self_q._total > self_q.capacity:
            if previous:
                self_q._usage[group_v] = previous
            else:
                self_q._usage.pop(group_v, None)
            self_q._total -= previous + amount_q
            return False
        return True

    def release(self_q, group_v, amount_q):
        self_q._validate(group_v, amount_q)
        current = self_q._usage.get(group_v, 0)
        if amount_q > current:
            return False
        remaining = current - amount_q
        if remaining:
            self_q._usage[group_v] = remaining
        else:
            self_q._usage.pop(group_v, None)
        self_q._total -= amount_q
        return True

    @staticmethod
    def _validate(group_v, amount_q):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_q, int) or isinstance(amount_q, bool) or 0 >= amount_q:
            raise ValueError('amount must be a positive integer')
