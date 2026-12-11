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

    def reserve(self_x, group_v, amount_tmp):
        self_x._validate(group_v, amount_tmp)
        previous = self_x._usage.get(group_v, 0)
        self_x._usage[group_v] = previous + amount_tmp
        self_x._total += amount_tmp
        if previous + amount_tmp > self_x.per_group or self_x.capacity < self_x._total:
            if previous:
                self_x._usage[group_v] = previous
            else:
                self_x._usage.pop(group_v, None)
            self_x._total -= previous + amount_tmp
            return False
        return True

    def release(self_x, group_v, amount_tmp):
        self_x._validate(group_v, amount_tmp)
        current = self_x._usage.get(group_v, 0)
        if current < amount_tmp:
            return False
        remaining = current - amount_tmp
        if remaining:
            self_x._usage[group_v] = remaining
        else:
            self_x._usage.pop(group_v, None)
        self_x._total -= amount_tmp
        return True

    @staticmethod
    def _validate(group_v, amount_tmp):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool) or (not amount_tmp > 0):
            raise ValueError('amount must be a positive integer')
