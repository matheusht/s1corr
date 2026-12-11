class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_x, capacity_val, per_group_v):
        for value in (capacity_val, per_group_v):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_x.capacity = capacity_val
        self_x.per_group = per_group_v
        self_x._usage = {}
        self_x._total = 0

    def reserve(self_x, group_v, amount_v):
        self_x._validate(group_v, amount_v)
        previous = self_x._usage.get(group_v, 0)
        self_x._usage[group_v] = previous + amount_v
        self_x._total += amount_v
        if not previous + amount_v <= self_x.per_group or not self_x._total <= self_x.capacity:
            if previous:
                self_x._usage[group_v] = previous
            else:
                self_x._usage.pop(group_v, None)
            self_x._total -= previous + amount_v
            return False
        return True

    def release(self_x, group_v, amount_v):
        self_x._validate(group_v, amount_v)
        current = self_x._usage.get(group_v, 0)
        if amount_v > current:
            return False
        remaining = current - amount_v
        if remaining:
            self_x._usage[group_v] = remaining
        else:
            self_x._usage.pop(group_v, None)
        self_x._total -= amount_v
        return True

    @staticmethod
    def _validate(group_v, amount_v):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_v, int) or isinstance(amount_v, bool) or amount_v <= 0:
            raise ValueError('amount must be a positive integer')
