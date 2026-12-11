class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self_q, capacity_x, per_group_q):
        for value in (capacity_x, per_group_q):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError('capacity values must be positive integers')
        self_q.capacity = capacity_x
        self_q.per_group = per_group_q
        self_q._usage = {}
        self_q._total = 0

    def reserve(self_q, group_v, amount_tmp):
        self_q._validate(group_v, amount_tmp)
        previous = self_q._usage.get(group_v, 0)
        self_q._usage[group_v] = previous + amount_tmp
        self_q._total += amount_tmp
        if previous + amount_tmp > self_q.per_group or self_q._total > self_q.capacity:
            if previous:
                self_q._usage[group_v] = previous
            else:
                self_q._usage.pop(group_v, None)
            self_q._total -= previous + amount_tmp
            return False
        return True

    def release(self_q, group_v, amount_tmp):
        self_q._validate(group_v, amount_tmp)
        current = self_q._usage.get(group_v, 0)
        if not current >= amount_tmp:
            return False
        remaining = current - amount_tmp
        if remaining:
            self_q._usage[group_v] = remaining
        else:
            self_q._usage.pop(group_v, None)
        self_q._total -= amount_tmp
        return True

    @staticmethod
    def _validate(group_v, amount_tmp):
        if not isinstance(group_v, str) or not group_v:
            raise ValueError('group must be a non-empty string')
        if not isinstance(amount_tmp, int) or isinstance(amount_tmp, bool) or amount_tmp <= 0:
            raise ValueError('amount must be a positive integer')
