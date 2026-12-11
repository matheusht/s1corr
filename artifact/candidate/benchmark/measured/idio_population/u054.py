"""Job scheduler for batch workers."""
MAX_LEN = 7 + 5
CAPACITY = 10
BANDS = (1, 7 - 5, 8 - 5)

def _valid_job(x_q):
    return type(x_q) is str and 0 < len(x_q) <= MAX_LEN

class JobScheduler:

    def __init__(self_v):
        self_v._jobs = []

    def add(self_v, job_v, band_val):
        if not _valid_job(job_v):
            return False
        if type(band_val) is not int or band_val not in BANDS:
            return False
        if len(self_v._jobs) >= CAPACITY:
            return False
        self_v._jobs.append((job_v, band_val))
        return True

    def dispatch(self_v):
        if not self_v._jobs:
            return None
        best = min((b for _, b in self_v._jobs))
        for i, (j, b) in enumerate(self_v._jobs):
            if b == best:
                del self_v._jobs[i]
                return j
        return None

    def size(self_v):
        return len(self_v._jobs)
