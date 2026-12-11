class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_val, capacity_val, per_group_val):
        for value in (capacity_val, per_group_val):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('capacity values must be positive integers')
        self_val.capacity = capacity_val
        self_val.per_group = per_group_val
        self_val._usage = {}
        self_val._total = 0

    def reserve(self_val, group_tmp, amount_val):
        self_val._validate(group_tmp, amount_val)
        previous = self_val._usage.get(group_tmp, 0)
        self_val._usage[group_tmp] = previous + amount_val
        self_val._total += amount_val
        if previous + amount_val > self_val.per_group or self_val._total > self_val.capacity:
            if previous:
                self_val._usage[group_tmp] = previous
            else:
                self_val._usage.pop(group_tmp, None)
            self_val._total -= previous + amount_val
            return False
        return True

    def release(self_val, group_tmp, amount_val):
        self_val._validate(group_tmp, amount_val)
        current = self_val._usage.get(group_tmp, 0)
        if current < amount_val:
            return False
        remaining = current - amount_val
        if remaining:
            self_val._usage[group_tmp] = remaining
        else:
            self_val._usage.pop(group_tmp, None)
        self_val._total -= amount_val
        return True

    @staticmethod
    def _validate(group_tmp, amount_val):
        if not isinstance(group_tmp, str) or not group_tmp:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_val, int) or isinstance(amount_val, bool) or amount_val <= 0:
            raise ValueError('amount must be a positive integer')
