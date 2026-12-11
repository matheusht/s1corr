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

cases = [
    ((0, 0, 628, 0), (0, 0, True)),
    ((0, 0, 629, 0), (1, 0, False)),
    ((1, 0, 0, 4), (2, 0, False)),
    ((2, 0, 629, 4), (3, 8, False)),
    ((2, 0, 629, 14), (3, 15, False)),
    ((5, 0, 629, 10), (5, 14, False)),
    ((2, 8, 628, 7), (2, 8, False)),
    ((2, 8, 628, 8), (0, 0, True)),
    ((4, 9, 123, 8), (4, 9, False)),
]
for args, expected in cases:
    check(submission.login_transition(*args) == expected, 'transition %r' % (args,))
print('ok')

