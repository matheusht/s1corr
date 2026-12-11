class AllocationGovernor:
    """Governor for bounded group resource allocations."""

    def __init__(self, capacity, per_group):
        for value in (capacity, per_group):
            if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
                raise ValueError("capacity values must be positive integers")
        self.capacity = capacity
        self.per_group = per_group
        self._usage = {}
        self._total = 0

    def reserve(self, group, amount):
        self._validate(group, amount)
        current = self._usage.get(group, 0)
        if current + amount > self.per_group or self._total + amount > self.capacity:
            return False
        self._usage[group] = current + amount
        self._total += amount
        return True

    def release(self, group, amount):
        self._validate(group, amount)
        current = self._usage.get(group, 0)
        if current < amount:
            return False
        remaining = current - amount
        if remaining:
            self._usage[group] = remaining
        else:
            self._usage.pop(group, None)
        self._total -= amount
        return True

    @staticmethod
    def _validate(group, amount):
        if not isinstance(group, str) or not group:
            raise ValueError("group must be a non-empty string")
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("amount must be a positive integer")
