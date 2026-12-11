class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_q, capacity_val, per_group_val):
        for value in (capacity_val, per_group_val):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_q.capacity = capacity_val
        self_q.per_group = per_group_val
        self_q._usage = {}
        self_q._total = 0

    def reserve(self_q, group_v, amount_val):
        self_q._validate(group_v, amount_val)
        previous = self_q._usage.get(group_v, 0)
        self_q._usage[group_v] = previous + amount_val
        self_q._total += amount_val
        if self_q.per_group < previous + amount_val or self_q.capacity < self_q._total:
            if previous:
                self_q._usage[group_v] = previous
            else:
                self_q._usage.pop(group_v, None)
            self_q._total -= previous + amount_val
            return False
        return True

    def release(self_q, group_v, amount_val):
        self_q._validate(group_v, amount_val)
        current = self_q._usage.get(group_v, 0)
        if current < amount_val:
            return False
        remaining = current - amount_val
        if remaining:
            self_q._usage[group_v] = remaining
        else:
            self_q._usage.pop(group_v, None)
        self_q._total -= amount_val
        return True

    @staticmethod
    def _validate(group_v, amount_val):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_val, int) or isinstance(amount_val, bool) or amount_val <= 0:
            raise ValueError('amount must be a positive integer')
