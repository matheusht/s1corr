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

active_cases = [
    (3, 0, 0, 0), (3, 0, 19, 0), (6, 5, 10, 0),
    (18, 20, 39, 0), (24, 1, 2, 0), (30, 31, 50, 0),
]
inactive_cases = [
    (4, 0, 0, 0), (0, 0, 0, 0),
    (3, 0, 20, 0), (3, 5, 4, 0), (6, 5, 30, 0),
    (18, 20, 25, 1), (24, 1, 2, 1), (30, 31, 63, 0),
]
for token, issued, now, revoked in active_cases:
    check(submission.session_active(token, issued, now, revoked) is True,
          'active %d/%d/%d/%d' % (token, issued, now, revoked))
for token, issued, now, revoked in inactive_cases:
    check(submission.session_active(token, issued, now, revoked) is False,
          'inactive %d/%d/%d/%d' % (token, issued, now, revoked))
print('ok')

