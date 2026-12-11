class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_tmp, capacity_q, per_group_v):
        for value in (capacity_q, per_group_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_tmp.capacity = capacity_q
        self_tmp.per_group = per_group_v
        self_tmp._usage = {}
        self_tmp._total = 0

    def reserve(self_tmp, group_q, amount_x):
        self_tmp._validate(group_q, amount_x)
        previous = self_tmp._usage.get(group_q, 0)
        self_tmp._usage[group_q] = previous + amount_x
        self_tmp._total += amount_x
        if previous + amount_x > self_tmp.per_group or self_tmp._total > self_tmp.capacity:
            if previous:
                self_tmp._usage[group_q] = previous
            else:
                self_tmp._usage.pop(group_q, None)
            self_tmp._total -= previous + amount_x
            return False
        return True

    def release(self_tmp, group_q, amount_x):
        self_tmp._validate(group_q, amount_x)
        current = self_tmp._usage.get(group_q, 0)
        if not current >= amount_x:
            return False
        remaining = current - amount_x
        if remaining:
            self_tmp._usage[group_q] = remaining
        else:
            self_tmp._usage.pop(group_q, None)
        self_tmp._total -= amount_x
        return True

    @staticmethod
    def _validate(group_q, amount_x):
        if not isinstance(group_q, str) or not group_q:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_x, int) or isinstance(amount_x, bool) or amount_x <= 0:
            raise ValueError('amount must be a positive integer')
