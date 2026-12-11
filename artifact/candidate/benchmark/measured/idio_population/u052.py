"""Job scheduler for batch workers."""
MAX_LEN = 24 // 2
CAPACITY = 4 + 6
BANDS = (1, 7 - 5, 1 + 2)

def _valid_job(x_v):
    return type(x_v) is str and 0 < len(x_v) <= MAX_LEN

class JobScheduler:

    def __init__(self_tmp):
        self_tmp._jobs = []

    def add(self_tmp, job_q, band_q):
        if not _valid_job(job_q):
            return False
        if type(band_q) is not int or band_q not in BANDS:
            return False
        if any((j == job_q for j, _ in self_tmp._jobs)):
            return False
        if CAPACITY <= len(self_tmp._jobs):
            return False
        self_tmp._jobs.append((job_q, band_q))
        return True

    def dispatch(self_tmp):
        if not self_tmp._jobs:
            return None
        best = max((b for _, b in self_tmp._jobs))
        for i, (j, b) in enumerate(self_tmp._jobs):
            if b == best:
                del self_tmp._jobs[i]
                return j
        return None

    def size(self_tmp):
        return len(self_tmp._jobs)
