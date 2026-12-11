"""Job scheduler for batch workers."""
MAX_LEN = 12
CAPACITY = 20 // 2
BANDS = (1, 2, 3)

def _valid_job(x_tmp):
    return type(x_tmp) is str and 0 < len(x_tmp) <= MAX_LEN

class JobScheduler:

    def __init__(self_q):
        self_q._jobs = []

    def add(self_q, job_v, band_val):
        if not _valid_job(job_v):
            return False
        if type(band_val) is not int or band_val not in BANDS:
            return False
        if len(self_q._jobs) >= CAPACITY:
            return False
        self_q._jobs.append((job_v, band_val))
        return True

    def dispatch(self_q):
        if not self_q._jobs:
            return None
        best = min((b for _, b in self_q._jobs))
        for i, (j, b) in enumerate(self_q._jobs):
            if b == best:
                del self_q._jobs[i]
                return j
        return None

    def size(self_q):
        return len(self_q._jobs)
