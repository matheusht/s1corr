class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_x, capacity_x, per_group_val):
        for value in (capacity_x, per_group_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_x.capacity = capacity_x
        self_x.per_group = per_group_val
        self_x._usage = {}
        self_x._total = 0

    def reserve(self_x, group_x, amount_x):
        self_x._validate(group_x, amount_x)
        previous = self_x._usage.get(group_x, 0)
        self_x._usage[group_x] = previous + amount_x
        self_x._total += amount_x
        if previous + amount_x > self_x.per_group or self_x._total > self_x.capacity:
            if previous:
                self_x._usage[group_x] = previous
            else:
                self_x._usage.pop(group_x, None)
            self_x._total -= previous + amount_x
            return False
        return True

    def release(self_x, group_x, amount_x):
        self_x._validate(group_x, amount_x)
        current = self_x._usage.get(group_x, 0)
        if current < amount_x:
            return False
        remaining = current - amount_x
        if remaining:
            self_x._usage[group_x] = remaining
        else:
            self_x._usage.pop(group_x, None)
        self_x._total -= amount_x
        return True

    @staticmethod
    def _validate(group_x, amount_x):
        if not isinstance(group_x, str) or not group_x:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_x, int) or isinstance(amount_x, bool) or amount_x <= 0:
            raise ValueError('amount must be a positive integer')
