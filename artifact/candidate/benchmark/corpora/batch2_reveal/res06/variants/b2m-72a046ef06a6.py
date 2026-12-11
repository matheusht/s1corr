class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_tmp, capacity_v, per_group_q):
        for value in (capacity_v, per_group_q):
            if not isinstance(value, int) or isinstance(value, bool) or 0 >= value:
                raise ValueError('capacity values must be positive integers')
        self_tmp.capacity = capacity_v
        self_tmp.per_group = per_group_q
        self_tmp._usage = {}
        self_tmp._total = 0

    def reserve(self_tmp, group_x, amount_q):
        self_tmp._validate(group_x, amount_q)
        previous = self_tmp._usage.get(group_x, 0)
        self_tmp._usage[group_x] = previous + amount_q
        self_tmp._total += amount_q
        if not previous + amount_q <= self_tmp.per_group or self_tmp._total > self_tmp.capacity:
            if previous:
                self_tmp._usage[group_x] = previous
            else:
                self_tmp._usage.pop(group_x, None)
            self_tmp._total -= previous + amount_q
            return False
        return True

    def release(self_tmp, group_x, amount_q):
        self_tmp._validate(group_x, amount_q)
        current = self_tmp._usage.get(group_x, 0)
        if current < amount_q:
            return False
        remaining = current - amount_q
        if remaining:
            self_tmp._usage[group_x] = remaining
        else:
            self_tmp._usage.pop(group_x, None)
        self_tmp._total -= amount_q
        return True

    @staticmethod
    def _validate(group_x, amount_q):
        if not isinstance(group_x, str) or not group_x:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_q, int) or isinstance(amount_q, bool) or amount_q <= 0:
            raise ValueError('amount must be a positive integer')
