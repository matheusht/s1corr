class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_tmp, capacity_v, per_group_val):
        for value in (capacity_v, per_group_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_tmp.capacity = capacity_v
        self_tmp.per_group = per_group_val
        self_tmp._usage = {}
        self_tmp._total = 0

    def reserve(self_tmp, group_val, amount_val):
        self_tmp._validate(group_val, amount_val)
        previous = self_tmp._usage.get(group_val, 0)
        self_tmp._usage[group_val] = previous + amount_val
        self_tmp._total += amount_val
        if previous + amount_val > self_tmp.per_group or self_tmp._total > self_tmp.capacity:
            if previous:
                self_tmp._usage[group_val] = previous
            else:
                self_tmp._usage.pop(group_val, None)
            self_tmp._total -= previous + amount_val
            return False
        return True

    def release(self_tmp, group_val, amount_val):
        self_tmp._validate(group_val, amount_val)
        current = self_tmp._usage.get(group_val, 0)
        if not current >= amount_val:
            return False
        remaining = current - amount_val
        if remaining:
            self_tmp._usage[group_val] = remaining
        else:
            self_tmp._usage.pop(group_val, None)
        self_tmp._total -= amount_val
        return True

    @staticmethod
    def _validate(group_val, amount_val):
        if not isinstance(group_val, str) or not group_val:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_val, int) or isinstance(amount_val, bool) or 0 >= amount_val:
            raise ValueError('amount must be a positive integer')
