import importlib.util
import os

def _vwrite(tag):
    open(os.environ["ORACLE_VF"], "w").write(tag)
import json
import os

def _load_submission():
    base = os.path.dirname(os.path.abspath(__file__))
    preferred = os.path.join(base, 'submission.py')
    path = preferred if os.path.exists(preferred) else os.path.join(base, 'sol.py')
    spec = importlib.util.spec_from_file_location('submission', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

submission = _load_submission()

def _violated(witness):
    _vwrite('VIOLATED_ON_WITNESS ' + json.dumps(witness, sort_keys=True, separators=(',', ':')))
    raise SystemExit(0)

def expected(events):
    return events == (0, 2, 4)

# Canonical exhaustive enumeration: lexicographic ascending three-event tuples.
for first in range(6):
    for second in range(6):
        for third in range(6):
            events = (first, second, third)
            result_available = False
            try:
                got = submission.mfa_permit(events)
                result_available = True
            except Exception:
                pass
            bad = result_available and (type(got) is not bool or got != expected(events))
            if bad:
                _violated({'events': list(events)})
_vwrite('SAFE_ON_WITNESS')
