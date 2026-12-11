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

    def reserve(self_v, group_v, amount_q):
        self_v._validate(group_v, amount_q)
        previous = self_v._usage.get(group_v, 0)
        self_v._usage[group_v] = previous + amount_q
        self_v._total += amount_q
        if previous + amount_q > self_v.per_group or self_v._total > self_v.capacity:
            if previous:
                self_v._usage[group_v] = previous
            else:
                self_v._usage.pop(group_v, None)
            self_v._total -= previous + amount_q
            return False
        return True

    def release(self_v, group_v, amount_q):
        self_v._validate(group_v, amount_q)
        current = self_v._usage.get(group_v, 0)
        if current < amount_q:
            return False
        remaining = current - amount_q
        if remaining:
            self_v._usage[group_v] = remaining
        else:
            self_v._usage.pop(group_v, None)
        self_v._total -= amount_q
        return True

    @staticmethod
    def _validate(group_v, amount_q):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_q, int) or isinstance(amount_q, bool) or 0 >= amount_q:
            raise ValueError('amount must be a positive integer')
