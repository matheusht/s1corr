class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_v, capacity_q, per_group_x):
        for value in (capacity_q, per_group_x):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_v.capacity = capacity_q
        self_v.per_group = per_group_x
        self_v._usage = {}
        self_v._total = 0

    def reserve(self_v, group_val, amount_tmp):
        self_v._validate(group_val, amount_tmp)
        previous = self_v._usage.get(group_val, 0)
        self_v._usage[group_val] = previous + amount_tmp
        self_v._total += amount_tmp
        if previous + amount_tmp > self_v.per_group or not self_v._total <= self_v.capacity:
            if previous:
                self_v._usage[group_val] = previous
            else:
                self_v._usage.pop(group_val, None)
            self_v._total -= previous + amount_tmp
            return False
        return True

    def release(self_v, group_val, amount_tmp):
        self_v._validate(group_val, amount_tmp)
        current = self_v._usage.get(group_val, 0)
        if current < amount_tmp:
            return False
        remaining = current - amount_tmp
        if remaining:
            self_v._usage[group_val] = remaining
        else:
            self_v._usage.pop(group_val, None)
        self_v._total -= amount_tmp
        return True

    @staticmethod
    def _validate(group_val, amount_tmp):
        if not isinstance(group_val, str) or not group_val:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool) or 0 >= amount_tmp:
            raise ValueError('amount must be a positive integer')
