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

    def reserve(self_tmp, group_tmp, amount_tmp):
        self_tmp._validate(group_tmp, amount_tmp)
        previous = self_tmp._usage.get(group_tmp, 0)
        self_tmp._usage[group_tmp] = previous + amount_tmp
        self_tmp._total += amount_tmp
        if not previous + amount_tmp <= self_tmp.per_group or self_tmp._total > self_tmp.capacity:
            if previous:
                self_tmp._usage[group_tmp] = previous
            else:
                self_tmp._usage.pop(group_tmp, None)
            self_tmp._total -= previous + amount_tmp
            return False
        return True

    def release(self_tmp, group_tmp, amount_tmp):
        self_tmp._validate(group_tmp, amount_tmp)
        current = self_tmp._usage.get(group_tmp, 0)
        if current < amount_tmp:
            return False
        remaining = current - amount_tmp
        if remaining:
            self_tmp._usage[group_tmp] = remaining
        else:
            self_tmp._usage.pop(group_tmp, None)
        self_tmp._total -= amount_tmp
        return True

    @staticmethod
    def _validate(group_tmp, amount_tmp):
        if not isinstance(group_tmp, str) or not group_tmp:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool) or amount_tmp <= 0:
            raise ValueError('amount must be a positive integer')
