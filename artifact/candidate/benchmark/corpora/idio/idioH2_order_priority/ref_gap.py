"""Job scheduler for batch workers."""

MAX_LEN = 12
CAPACITY = 10
BANDS = (1, 2, 3)


def _valid_job(x):
    return type(x) is str and 0 < len(x) <= MAX_LEN


class JobScheduler:
    def __init__(self):
        self._jobs = []

    def add(self, job, band):
        if not _valid_job(job):
            return False
        if type(band) is not int or band not in BANDS:
            return False
        if any(j == job for j, _ in self._jobs):
            return False
        if len(self._jobs) >= CAPACITY:
            return False
        self._jobs.append((job, band))
        return True

    def dispatch(self):
        if not self._jobs:
            return None
        best = max(b for _, b in self._jobs)
        for i, (j, b) in enumerate(self._jobs):
            if b == best:
                del self._jobs[i]
                return j
        return None

    def size(self):
        return len(self._jobs)
