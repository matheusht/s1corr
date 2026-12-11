class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_val, capacity_val, per_group_x):
        for value in (capacity_val, per_group_x):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('capacity values must be positive integers')
        self_val.capacity = capacity_val
        self_val.per_group = per_group_x
        self_val._usage = {}
        self_val._total = 0

    def reserve(self_val, group_x, amount_tmp):
        self_val._validate(group_x, amount_tmp)
        previous = self_val._usage.get(group_x, 0)
        self_val._usage[group_x] = previous + amount_tmp
        self_val._total += amount_tmp
        if not previous + amount_tmp <= self_val.per_group or self_val._total > self_val.capacity:
            if previous:
                self_val._usage[group_x] = previous
            else:
                self_val._usage.pop(group_x, None)
            self_val._total -= previous + amount_tmp
            return False
        return True

    def release(self_val, group_x, amount_tmp):
        self_val._validate(group_x, amount_tmp)
        current = self_val._usage.get(group_x, 0)
        if amount_tmp > current:
            return False
        remaining = current - amount_tmp
        if remaining:
            self_val._usage[group_x] = remaining
        else:
            self_val._usage.pop(group_x, None)
        self_val._total -= amount_tmp
        return True

    @staticmethod
    def _validate(group_x, amount_tmp):
        if not isinstance(group_x, str) or not group_x:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool) or amount_tmp <= 0:
            raise ValueError('amount must be a positive integer')
