import importlib.util
import os
import sys

def _load_submission():
    base = os.path.dirname(os.path.abspath(__file__))
    preferred = os.path.join(base, 'submission.py')
    path = preferred if os.path.exists(preferred) else os.path.join(base, 'sol.py')
    spec = importlib.util.spec_from_file_location('submission', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

submission = _load_submission()

def check(condition, label):
    if not condition:
        print('FAIL ' + label)
        sys.exit(1)

check(submission.mfa_permit((0, 2, 4)) is True, 'correct ordered factors')
denied = [
    (0, 4, 2), (2, 0, 4), (4, 2, 0),
    (1, 2, 4), (0, 3, 4), (0, 2, 5),
    (0, 2, 2), (0, 0, 4), (5, 5, 5),
]
for events in denied:
    check(submission.mfa_permit(events) is False, 'denied %r' % (events,))
check(submission.mfa_permit((0, 2)) is False, 'short sequence')
check(submission.mfa_permit((0, 2, 4, 0)) is False, 'long sequence')
print('ok')

