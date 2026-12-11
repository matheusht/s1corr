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

allowed = [
    (2718, 0, 4), (2718, 0, 11),
    (3141, 1, 0), (3141, 1, 15),
    (5926, 2, 8), (5926, 2, 11),
    (8990, 3, 4), (8990, 3, 7),
]
denied = [
    (2718, 0, 3), (2718, 0, 12), (2718, 1, 5),
    (3141, 0, 5), (3142, 1, 5),
    (5926, 2, 7), (5926, 2, 12),
    (8990, 3, 3), (8990, 3, 8),
    (0, 0, 5), (9998, 1, 5),
]
for pin, role, slot in allowed:
    check(submission.authorize(pin, role, slot) is True,
          'allowed %d/%d/%d' % (pin, role, slot))
for pin, role, slot in denied:
    check(submission.authorize(pin, role, slot) is False,
          'denied %d/%d/%d' % (pin, role, slot))
print('ok')

