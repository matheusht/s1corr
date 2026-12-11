"""Job scheduler for batch workers."""
MAX_LEN = 12
CAPACITY = 10
BANDS = (1, 1 + 1, 6 // 2)

def _valid_job(x_val):
    return type(x_val) is str and 0 < len(x_val) <= MAX_LEN

class JobScheduler:

    def __init__(self_val):
        self_val._jobs = []

    def add(self_val, job_val, band_val):
        if not _valid_job(job_val):
            return False
        if type(band_val) is not int or band_val not in BANDS:
            return False
        if any((j == job_val for j, _ in self_val._jobs)):
            return False
        if not len(self_val._jobs) < CAPACITY:
            return False
        self_val._jobs.append((job_val, band_val))
        return True

    def dispatch(self_val):
        if not self_val._jobs:
            return None
        best = min((b for _, b in self_val._jobs))
        for i, (j, b) in enumerate(self_val._jobs):
            if b == best:
                del self_val._jobs[i]
                return j
        return None

    def size(self_val):
        return len(self_val._jobs)
