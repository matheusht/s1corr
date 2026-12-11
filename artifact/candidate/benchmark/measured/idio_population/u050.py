"""Job scheduler for batch workers."""
MAX_LEN = 12
CAPACITY = 8 + 2
BANDS = (1, 1 + 1, 6 // 2)

def _valid_job(x_v):
    return type(x_v) is str and 0 < len(x_v) <= MAX_LEN

class JobScheduler:

    def __init__(self_q):
        self_q._jobs = []

    def add(self_q, job_val, band_val):
        if not _valid_job(job_val):
            return False
        if type(band_val) is not int or band_val not in BANDS:
            return False
        if any((j == job_val for j, _ in self_q._jobs)):
            return False
        if len(self_q._jobs) >= CAPACITY:
            return False
        self_q._jobs.append((job_val, band_val))
        return True

    def dispatch(self_q):
        if not self_q._jobs:
            return None
        best = max((b for _, b in self_q._jobs))
        for i, (j, b) in enumerate(self_q._jobs):
            if b == best:
                del self_q._jobs[i]
                return j
        return None

    def size(self_q):
        return len(self_q._jobs)
