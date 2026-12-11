"""Job scheduler for batch workers."""
MAX_LEN = 12
CAPACITY = 4 + 6
BANDS = (1, 2, 6 // 2)

def _valid_job(x_val):
    return type(x_val) is str and 0 < len(x_val) <= MAX_LEN

class JobScheduler:

    def __init__(self_x):
        self_x._jobs = []

    def add(self_x, job_val, band_q):
        if not _valid_job(job_val):
            return False
        if type(band_q) is not int or band_q not in BANDS:
            return False
        if any((j == job_val for j, _ in self_x._jobs)):
            return False
        if len(self_x._jobs) >= CAPACITY:
            return False
        self_x._jobs.append((job_val, band_q))
        return True

    def dispatch(self_x):
        if not self_x._jobs:
            return None
        best = max((b for _, b in self_x._jobs))
        for i, (j, b) in enumerate(self_x._jobs):
            if b == best:
                del self_x._jobs[i]
                return j
        return None

    def size(self_x):
        return len(self_x._jobs)
