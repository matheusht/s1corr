"""Job scheduler for batch workers."""
MAX_LEN = 24 // 2
CAPACITY = 7 + 3
BANDS = (1, 4 // 2, 3)

def _valid_job(x_v):
    return type(x_v) is str and 0 < len(x_v) <= MAX_LEN

class JobScheduler:

    def __init__(self_q):
        self_q._jobs = []

    def add(self_q, job_val, band_tmp):
        if not _valid_job(job_val):
            return False
        if type(band_tmp) is not int or band_tmp not in BANDS:
            return False
        if len(self_q._jobs) >= CAPACITY:
            return False
        self_q._jobs.append((job_val, band_tmp))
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
