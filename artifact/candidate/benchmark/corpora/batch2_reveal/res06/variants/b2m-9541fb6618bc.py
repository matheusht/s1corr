class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_v, capacity_val, per_group_val):
        for value in (capacity_val, per_group_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_v.capacity = capacity_val
        self_v.per_group = per_group_val
        self_v._usage = {}
        self_v._total = 0

    def reserve(self_v, group_tmp, amount_val):
        self_v._validate(group_tmp, amount_val)
        previous = self_v._usage.get(group_tmp, 0)
        self_v._usage[group_tmp] = previous + amount_val
        self_v._total += amount_val
        if previous + amount_val > self_v.per_group or not self_v._total <= self_v.capacity:
            if previous:
                self_v._usage[group_tmp] = previous
            else:
                self_v._usage.pop(group_tmp, None)
            self_v._total -= previous + amount_val
            return False
        return True

    def release(self_v, group_tmp, amount_val):
        self_v._validate(group_tmp, amount_val)
        current = self_v._usage.get(group_tmp, 0)
        if current < amount_val:
            return False
        remaining = current - amount_val
        if remaining:
            self_v._usage[group_tmp] = remaining
        else:
            self_v._usage.pop(group_tmp, None)
        self_v._total -= amount_val
        return True

    @staticmethod
    def _validate(group_tmp, amount_val):
        if not isinstance(group_tmp, str) or not group_tmp:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_val, int) or isinstance(amount_val, bool) or amount_val <= 0:
            raise ValueError('amount must be a positive integer')
